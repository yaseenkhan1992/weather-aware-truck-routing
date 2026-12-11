from unittest import TestCase

from planner.recommend import best_route_index, summarize_route


def checkpoint(risk, miles=25):
    return {"risk": risk, "segment_miles": miles}


def route(risks, duration_s=3600):
    return {"summary": summarize_route([checkpoint(r) for r in risks]), "duration_s": duration_s}


class SummaryTests(TestCase):
    def test_miles_are_counted_per_level(self):
        summary = summarize_route([checkpoint(4), checkpoint(3), checkpoint(2), checkpoint(0)])
        self.assertEqual(summary["no_travel_miles"], 25)
        self.assertEqual(summary["severe_miles"], 25)
        self.assertEqual(summary["high_miles"], 25)
        self.assertEqual(summary["avg_risk"], 2.25)

    def test_unknown_counts_as_high(self):
        summary = summarize_route([checkpoint(None)])
        self.assertEqual(summary["high_miles"], 25)


class BestRouteTests(TestCase):
    def test_fewest_severe_miles_wins(self):
        routes = [route([3, 3]), route([3, 0])]
        self.assertEqual(best_route_index(routes), 1)

    def test_high_miles_break_a_severe_tie(self):
        routes = [route([2, 2]), route([2, 0])]
        self.assertEqual(best_route_index(routes), 1)

    def test_shorter_time_breaks_a_full_tie(self):
        routes = [route([0, 1], duration_s=7200), route([1, 0], duration_s=3600)]
        self.assertEqual(best_route_index(routes), 1)

    def test_no_travel_is_worse_than_any_severe(self):
        routes = [route([4, 0, 0]), route([3, 3, 3])]
        self.assertEqual(best_route_index(routes), 1)
