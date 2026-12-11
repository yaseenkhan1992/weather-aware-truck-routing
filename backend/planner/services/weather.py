from datetime import timedelta

import requests

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
BATCH_SIZE = 100


def hour_key(when):
    return when.strftime("%Y-%m-%dT%H:00")


def fetch_forecasts(points, start, end):
    """Hourly wind, rain and snow for every (lat, lng) point between start and end (UTC)."""
    forecasts = []
    for i in range(0, len(points), BATCH_SIZE):
        batch = points[i:i + BATCH_SIZE]
        try:
            response = requests.get(
                FORECAST_URL,
                params={
                    "latitude": ",".join(f"{lat:.3f}" for lat, lng in batch),
                    "longitude": ",".join(f"{lng:.3f}" for lat, lng in batch),
                    "hourly": "wind_speed_10m,rain,showers,snowfall",
                    "wind_speed_unit": "mph",
                    "precipitation_unit": "inch",
                    "timezone": "UTC",
                    "start_hour": hour_key(start),
                    "end_hour": hour_key(end + timedelta(hours=1)),
                },
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()
            # Yaseen : Open-Meteo returns a single object (not a list) for one point
            forecasts += data if isinstance(data, list) else [data]
        except requests.RequestException:
            forecasts += [None] * len(batch)
    return forecasts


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
