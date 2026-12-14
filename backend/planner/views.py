import logging
from datetime import timedelta, timezone

import requests
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .checkpoints import make_checkpoints
from .grid import build_grid
from .recommend import best_route_index, summarize_route
from .risk import checkpoint_risk, weather_score
from .serializers import HeatmapRequestSerializer, PlanRequestSerializer
from .services.geocode import geocode
from .services.routes import get_routes
from .services.weather import conditions_at, fetch_forecasts

logger = logging.getLogger(__name__)

MAX_MAP_POINTS = 1000
HEATMAP_HOURS = 48


@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})


@api_view(["POST"])
def plan(request):
    serializer = PlanRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data
    departure = data["departure"].astimezone(timezone.utc)

    try:
        origin = geocode(data["origin"])
        destination = geocode(data["destination"])
        routes = get_routes(origin, destination)
    except ValueError as error:
        return Response({"error": str(error)}, status=status.HTTP_400_BAD_REQUEST)
    except requests.RequestException as error:
        # Yaseen : do not log the error itself, its URL contains the API key
        answer = error.response.text[:200] if error.response is not None else "no answer"
        logger.error("Routing failed: %s %s", type(error).__name__, answer)
        return Response({"error": "Routing service is not reachable, try again"}, status=status.HTTP_502_BAD_GATEWAY)

    for route in routes:
        route["checkpoints"] = make_checkpoints(
            route["coordinates"], data["interval_miles"], departure, route["duration_s"]
        )

    add_weather_and_risk(routes, data["load_weight"])

    for route in routes:
        route["summary"] = summarize_route(route["checkpoints"])

    best = best_route_index(routes)
    warning = None
    if routes[best]["summary"]["no_travel_miles"] > 0:
        warning = "Even the safest route has No Travel conditions. Consider delaying the trip."

    return Response({
        "origin": origin,
        "destination": destination,
        "recommended_index": best,
        "warning": warning,
        "routes": [route_json(route) for route in routes],
    })


@api_view(["POST"])
def heatmap(request):
    serializer = HeatmapRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    grid = build_grid(data["points"])
    start = data["departure"].astimezone(timezone.utc)
    hours = [start + timedelta(hours=h) for h in range(HEATMAP_HOURS + 1)]
    forecasts = fetch_forecasts([(cell["lat"], cell["lng"]) for cell in grid["cells"]], hours[0], hours[-1])

    # Yaseen : all 49 hours go in one response, so moving the slider needs no new request
    cells = [
        {
            "row": cell["row"],
            "col": cell["col"],
            "scores": [weather_score(*conditions_at(forecast, hour)) for hour in hours],
        }
        for cell, forecast in zip(grid["cells"], forecasts)
    ]
    return Response({**grid, "start": start.isoformat(), "cells": cells})


def add_weather_and_risk(routes, load_weight):
    # Yaseen : one weather call for all checkpoints of all routes
    checkpoints = [cp for route in routes for cp in route["checkpoints"]]
    start = min(cp["eta"] for cp in checkpoints)
    end = max(cp["eta"] for cp in checkpoints)
    forecasts = fetch_forecasts([(cp["lat"], cp["lng"]) for cp in checkpoints], start, end)

    for cp, forecast in zip(checkpoints, forecasts):
        wind, rain, snow = conditions_at(forecast, cp["eta"])
        cp["wind_mph"], cp["rain_in"], cp["snow_in"] = wind, rain, snow
        cp["risk"] = checkpoint_risk(wind, rain, snow, load_weight)


def route_json(route):
    coordinates = route["coordinates"]
    step = max(1, len(coordinates) // MAX_MAP_POINTS)
    return {
        "coordinates": coordinates[::step] + [coordinates[-1]],
        "distance_miles": round(route["distance_m"] / 1609.34, 1),
        "duration_hours": round(route["duration_s"] / 3600, 1),
        "summary": route["summary"],
        "checkpoints": [
            {
                "lat": cp["lat"],
                "lng": cp["lng"],
                "miles": cp["miles"],
                "eta": cp["eta"].isoformat(),
                "risk": cp["risk"],
                "wind_mph": cp["wind_mph"],
                "rain_in": cp["rain_in"],
                "snow_in": cp["snow_in"],
            }
            for cp in route["checkpoints"]
        ],
    }
