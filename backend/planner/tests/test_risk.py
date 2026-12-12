from unittest import TestCase

from planner.risk import (
    HIGH, LOW, MODERATE, NO_TRAVEL, SEVERE,
    checkpoint_risk, rain_level, snow_level, weather_score, wind_level,
)


class WindTests(TestCase):
    def test_thresholds(self):
        self.assertEqual(wind_level(24.9), LOW)
        self.assertEqual(wind_level(25), MODERATE)
        self.assertEqual(wind_level(35), HIGH)
        self.assertEqual(wind_level(45), SEVERE)
        self.assertEqual(wind_level(55), NO_TRAVEL)


class RainTests(TestCase):
    def test_thresholds(self):
        self.assertEqual(rain_level(0.05), LOW)
        self.assertEqual(rain_level(0.10), MODERATE)
        self.assertEqual(rain_level(0.30), HIGH)
        self.assertEqual(rain_level(1.00), SEVERE)
        self.assertEqual(rain_level(1.01), NO_TRAVEL)


class SnowTests(TestCase):
    def test_thresholds(self):
        self.assertEqual(snow_level(0.4), LOW)
        self.assertEqual(snow_level(0.5), MODERATE)
        self.assertEqual(snow_level(1.5), HIGH)
        self.assertEqual(snow_level(3.0), SEVERE)
        self.assertEqual(snow_level(3.1), NO_TRAVEL)


class CheckpointTests(TestCase):
    def test_worst_condition_wins(self):
        self.assertEqual(checkpoint_risk(10, 0.3, 0, 20000), HIGH)

    def test_heavy_load_in_high_wind_is_severe(self):
        self.assertEqual(checkpoint_risk(38, 0, 0, 40000), HIGH)
        self.assertEqual(checkpoint_risk(38, 0, 0, 45000), SEVERE)

    def test_heavy_load_in_severe_wind_is_no_travel(self):
        self.assertEqual(checkpoint_risk(48, 0, 0, 30000), SEVERE)
        self.assertEqual(checkpoint_risk(48, 0, 0, 35000), NO_TRAVEL)

    def test_missing_weather_is_unknown(self):
        self.assertIsNone(checkpoint_risk(None, 0, 0, 20000))


class WeatherScoreTests(TestCase):
    def test_score_matches_the_level_limits(self):
        self.assertEqual(weather_score(0, 0, 0), 0)
        self.assertEqual(weather_score(25, 0, 0), 1)
        self.assertEqual(weather_score(30, 0, 0), 1.5)
        self.assertEqual(weather_score(0, 0, 2.5), 3.5)
        self.assertEqual(weather_score(80, 0, 0), 4)

    def test_missing_weather_has_no_score(self):
        self.assertIsNone(weather_score(10, None, 0))
