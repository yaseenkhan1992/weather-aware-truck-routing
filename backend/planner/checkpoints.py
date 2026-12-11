import math
from datetime import timedelta


def distance_miles(a, b):
    lat1, lng1, lat2, lng2 = map(math.radians, [a[0], a[1], b[0], b[1]])
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lng2 - lng1) / 2) ** 2
    return 3958.8 * 2 * math.asin(math.sqrt(h))


def make_checkpoints(coordinates, interval_miles, departure, duration_s):
    total_miles = sum(distance_miles(a, b) for a, b in zip(coordinates, coordinates[1:]))
    checkpoints = []
    miles_so_far = 0
    last_checkpoint_miles = 0

    def add(point):
        share = miles_so_far / total_miles if total_miles else 0
        checkpoints.append({
            "lat": point[0],
            "lng": point[1],
            "miles": round(miles_so_far, 1),
            "segment_miles": miles_so_far - last_checkpoint_miles,
            "eta": departure + timedelta(seconds=duration_s * share),
        })

    add(coordinates[0])
    for previous, point in zip(coordinates, coordinates[1:]):
        miles_so_far += distance_miles(previous, point)
        if miles_so_far - last_checkpoint_miles >= interval_miles:
            add(point)
            last_checkpoint_miles = miles_so_far

    if miles_so_far > last_checkpoint_miles:
        add(coordinates[-1])
    return checkpoints
