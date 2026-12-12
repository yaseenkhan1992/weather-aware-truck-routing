from unittest.mock import patch

from django.test import SimpleTestCase

TRIP = {
    "origin": "Dallas, TX",
    "destination": "Waco, TX",
    "departure": "2026-12-12T08:00:00Z",
    "load_weight": 35000,
    "interval_miles": 25,
}


def fake_route(lng):
    return {
        "coordinates": [[32.0 + i * 0.1, lng] for i in range(11)],
        "distance_m": 111000,
        "duration_s": 7200,
    }


def fake_forecasts(points, start, end):
    # 50 mph wind on the -97 route, calm on the -96 route
    return [
        {
            "hourly": {
                "time": [f"2026-12-12T{hour:02}:00" for hour in range(24)],
                "wind_speed_10m": [50 if lng == -97 else 5] * 24,
                "rain": [0] * 24,
                "showers": [0] * 24,
                "snowfall": [0] * 24,
            }
        }
        for lat, lng in points
    ]


@patch("planner.views.fetch_forecasts", side_effect=fake_forecasts)
@patch("planner.views.get_routes")
@patch("planner.views.geocode", return_value={"lat": 32, "lng": -97, "label": "Somewhere"})
class PlanViewTests(SimpleTestCase):
    def post(self, trip):
        return self.client.post("/api/plan/", trip, content_type="application/json")

    def test_recommends_the_calm_route(self, geocode, get_routes, forecasts):
        get_routes.return_value = [fake_route(-97), fake_route(-96)]
        data = self.post(TRIP).json()

        self.assertEqual(data["recommended_index"], 1)
        self.assertIsNone(data["warning"])
        self.assertEqual(data["routes"][0]["checkpoints"][0]["risk"], 4)
        self.assertEqual(data["routes"][1]["checkpoints"][0]["risk"], 0)

    def test_warns_when_every_route_is_no_travel(self, geocode, get_routes, forecasts):
        get_routes.return_value = [fake_route(-97)]
        self.assertIn("No Travel", self.post(TRIP).json()["warning"])

    def test_missing_field_returns_400(self, geocode, get_routes, forecasts):
        self.assertEqual(self.post({"origin": "Dallas, TX"}).status_code, 400)

    def test_unknown_place_returns_400(self, geocode, get_routes, forecasts):
        geocode.side_effect = ValueError("Could not find 'xyz'")
        response = self.post(TRIP)
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"], "Could not find 'xyz'")


@patch("planner.views.fetch_forecasts", side_effect=fake_forecasts)
class HeatmapViewTests(SimpleTestCase):
    def test_returns_49_hours_for_every_cell(self, forecasts):
        body = {"departure": "2026-12-12T00:00:00Z", "points": [[32, -97], [33, -97]]}
        data = self.client.post("/api/heatmap/", body, content_type="application/json").json()

        self.assertEqual(forecasts.call_count, 1)
        self.assertTrue(data["cells"])
        self.assertTrue(all(len(cell["scores"]) == 49 for cell in data["cells"]))
