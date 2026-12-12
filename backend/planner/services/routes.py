from concurrent.futures import ThreadPoolExecutor

import requests
from django.conf import settings

ORS_URL = "https://api.heigit.org/openrouteservice/v2"
DETOUR_OFFSETS = [0.2, 0.15, 0.1, 0.05]
SNAP_RADIUS_M = 10000
MAX_REPEATED_SHARE = 0.05


def ors_post(path, body):
    return requests.post(
        f"{ORS_URL}/{path}",
        headers={"Authorization": settings.ORS_API_KEY},
        json=body,
        timeout=60,
    )


def fetch_route(points):
    response = ors_post(
        "directions/driving-hgv/geojson",
        {"coordinates": [[p["lng"], p["lat"]] for p in points]},
    )
    # Yaseen : 400 and 404 mean no road connects these points, other errors are real failures
    if response.status_code in (400, 404):
        return None
    response.raise_for_status()

    feature = response.json()["features"][0]
    return {
        "coordinates": [[lat, lng] for lng, lat in feature["geometry"]["coordinates"]],
        "distance_m": feature["properties"]["summary"]["distance"],
        "duration_s": feature["properties"]["summary"]["duration"],
    }


def detour_point(start, end, side, offset):
    # Yaseen : a point beside the midpoint, pushed left or right of the straight line
    mid_lat = (start["lat"] + end["lat"]) / 2
    mid_lng = (start["lng"] + end["lng"]) / 2
    d_lat = end["lat"] - start["lat"]
    d_lng = end["lng"] - start["lng"]
    return {"lat": mid_lat + d_lng * offset * side, "lng": mid_lng - d_lat * offset * side}


def snap_to_road(points):
    response = ors_post(
        "snap/driving-hgv",
        {"locations": [[p["lng"], p["lat"]] for p in points], "radius": SNAP_RADIUS_M},
    )
    response.raise_for_status()
    # Yaseen : ORS returns null for a point with no road nearby
    return [
        {"lng": found["location"][0], "lat": found["location"][1]} if found else None
        for found in response.json()["locations"]
    ]


def same_road(route, other):
    return abs(route["distance_m"] - other["distance_m"]) < 0.01 * other["distance_m"]


def repeated_share(coordinates):
    """Share of road pieces driven twice, which happens when a detour enters a dead end."""
    pieces = [frozenset((tuple(a), tuple(b))) for a, b in zip(coordinates, coordinates[1:])]
    return 1 - len(set(pieces)) / len(pieces)


def fetch_detour(start, end, points, known_routes):
    backup = None
    for point in points:
        route = fetch_route([start, point, end]) if point else None
        if route is None or any(same_road(route, known) for known in known_routes):
            continue
        if repeated_share(route["coordinates"]) < MAX_REPEATED_SHARE:
            return route
        backup = backup or route
    return backup


def get_routes(start, end):
    left = [detour_point(start, end, 1, offset) for offset in DETOUR_OFFSETS]
    right = [detour_point(start, end, -1, offset) for offset in DETOUR_OFFSETS]
    start, end, *detours = snap_to_road([start, end, *left, *right])

    direct = fetch_route([start, end]) if start and end else None
    if direct is None:
        raise ValueError("No truck route found between these places")

    # Yaseen : ORS alternatives only work under 100 km, so we make our own two detours
    left, right = detours[:len(left)], detours[len(left):]
    with ThreadPoolExecutor() as pool:
        found = pool.map(lambda points: fetch_detour(start, end, points, [direct]), [left, right])
    routes = [direct] + [route for route in found if route]

    # Yaseen : near a coast one side is only water, so take a smaller detour on the other side
    if len(routes) < 3:
        extra = fetch_detour(start, end, left[::-1] + right[::-1], routes)
        routes += [extra] if extra else []
    return routes
