import requests
from django.conf import settings

ROUTE_URL = "https://api.heigit.org/openrouteservice/v2/directions/driving-hgv/geojson"


def fetch_route(points):
    response = requests.post(
        ROUTE_URL,
        headers={"Authorization": settings.ORS_API_KEY},
        json={"coordinates": [[p["lng"], p["lat"]] for p in points]},
        timeout=90,
    )
    if not response.ok:
        return None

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


def get_routes(start, end):
    direct = fetch_route([start, end])
    if direct is None:
        raise ValueError("No truck route found between these places")

    # Yaseen : ORS alternatives only work under 100 km, so we force detours through side points
    routes = [direct]
    for side in (1, -1):
        for offset in (0.2, 0.1, 0.05):
            route = fetch_route([start, detour_point(start, end, side, offset), end])
            if route:
                routes.append(route)
                break
    return routes
