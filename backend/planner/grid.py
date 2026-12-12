import math

# Yaseen : Open-Meteo allows 600 points a minute, 12 keeps one trip near 220
CELLS_ON_LONG_SIDE = 12
MIN_CELL_DEGREES = 0.1


def lat_to_y(lat):
    # Yaseen : web maps stretch latitude (Mercator), so rows must be even in y, not in lat
    return math.degrees(math.asinh(math.tan(math.radians(lat))))


def y_to_lat(y):
    return math.degrees(math.atan(math.sinh(math.radians(y))))


def build_grid(points):
    """Square cells covering the route points, plus one extra cell on every side of them."""
    xs = [lng for lat, lng in points]
    ys = [lat_to_y(lat) for lat, lng in points]
    size = max((max(xs) - min(xs)) / CELLS_ON_LONG_SIDE, (max(ys) - min(ys)) / CELLS_ON_LONG_SIDE, MIN_CELL_DEGREES)
    # Yaseen : two cells of margin, the outer one stays empty so the heatmap fades out softly
    west = min(xs) - 2 * size
    north = max(ys) + 2 * size

    corridor = set()
    for x, y in zip(xs, ys):
        row, col = int((north - y) / size), int((x - west) / size)
        corridor.update((row + r, col + c) for r in (-1, 0, 1) for c in (-1, 0, 1))

    rows = max(row for row, col in corridor) + 2
    cols = max(col for row, col in corridor) + 2
    return {
        "rows": rows,
        "cols": cols,
        "bounds": [[y_to_lat(north - rows * size), west], [y_to_lat(north), west + cols * size]],
        "cells": [
            {"row": row, "col": col, "lat": y_to_lat(north - (row + 0.5) * size), "lng": west + (col + 0.5) * size}
            for row, col in sorted(corridor)
        ],
    }
