from datetime import datetime, timezone
from unittest import TestCase

from planner.checkpoints import distance_miles, make_checkpoints

DEPARTURE = datetime(2026, 12, 11, 8, 0, tzinfo=timezone.utc)


class CheckpointTests(TestCase):
    def test_one_degree_of_latitude_is_about_69_miles(self):
        self.assertAlmostEqual(distance_miles((0, 0), (1, 0)), 69.1, places=1)

    def test_checkpoints_follow_the_interval_and_end_at_destination(self):
        line = [(i * 0.1, 0) for i in range(31)]  # ~207 miles straight north
        checkpoints = make_checkpoints(line, 50, DEPARTURE, 4 * 3600)

        self.assertEqual(checkpoints[0]["miles"], 0)
        self.assertEqual(checkpoints[-1]["lat"], 3.0)
        self.assertTrue(all(cp["segment_miles"] < 60 for cp in checkpoints))

    def test_eta_grows_with_distance(self):
        line = [(i * 0.1, 0) for i in range(31)]
        checkpoints = make_checkpoints(line, 50, DEPARTURE, 4 * 3600)

        self.assertEqual(checkpoints[0]["eta"], DEPARTURE)
        self.assertEqual(checkpoints[-1]["eta"].hour, 12)
