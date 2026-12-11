import requests
from django.conf import settings

GEOCODE_URL = "https://api.heigit.org/pelias/v1/search"


def geocode(place):
    response = requests.get(
        GEOCODE_URL,
        params={"api_key": settings.ORS_API_KEY, "text": place, "size": 1, "boundary.country": "US"},
        timeout=20,
    )
    response.raise_for_status()
    features = response.json()["features"]
    if not features:
        raise ValueError(f"Could not find '{place}'")

    lng, lat = features[0]["geometry"]["coordinates"]
    return {"lat": lat, "lng": lng, "label": features[0]["properties"]["label"]}
