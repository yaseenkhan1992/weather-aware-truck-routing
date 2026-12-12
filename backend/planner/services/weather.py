from datetime import timedelta

import requests
from django.core.cache import cache

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
BATCH_SIZE = 100
CACHE_SECONDS = 30 * 60


def hour_key(when):
    return when.strftime("%Y-%m-%dT%H:00")


def fetch_batch(places, start, end):
    try:
        response = requests.get(
            FORECAST_URL,
            params={
                "latitude": ",".join(str(lat) for lat, lng in places),
                "longitude": ",".join(str(lng) for lat, lng in places),
                "hourly": "wind_speed_10m,rain,showers,snowfall",
                "wind_speed_unit": "mph",
                "precipitation_unit": "inch",
                "timezone": "UTC",
                "start_hour": start,
                "end_hour": end,
            },
            timeout=30,
        )
        response.raise_for_status()
    except requests.RequestException:
        return []
    data = response.json()
    # Yaseen : Open-Meteo returns a single object (not a list) for one point
    return data if isinstance(data, list) else [data]


def fetch_forecasts(points, start, end):
    """Hourly wind, rain and snow for every (lat, lng) point between start and end (UTC)."""
    start, end = hour_key(start), hour_key(end + timedelta(hours=1))
    # Yaseen : Open-Meteo counts every point, so points within 0.1 degree share one forecast
    places = [(round(lat, 1), round(lng, 1)) for lat, lng in points]
    keys = {place: f"{place[0]},{place[1]},{start},{end}" for place in places}

    saved = cache.get_many(keys.values())
    missing = [place for place, key in keys.items() if key not in saved]
    for i in range(0, len(missing), BATCH_SIZE):
        batch = missing[i:i + BATCH_SIZE]
        new = {keys[place]: forecast for place, forecast in zip(batch, fetch_batch(batch, start, end))}
        cache.set_many(new, CACHE_SECONDS)
        saved.update(new)
    return [saved.get(keys[place]) for place in places]


def conditions_at(forecast, when):
    if forecast is None:
        return None, None, None
    hourly = forecast["hourly"]
    key = hour_key(when + timedelta(minutes=30))
    if key not in hourly["time"]:
        return None, None, None

    i = hourly["time"].index(key)
    wind = hourly["wind_speed_10m"][i]
    rain = hourly["rain"][i]
    showers = hourly["showers"][i]
    snow = hourly["snowfall"][i]
    if rain is not None and showers is not None:
        rain += showers
    return wind, rain, snow
