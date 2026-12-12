from unittest import TestCase

from planner.grid import build_grid, lat_to_y, y_to_lat


class GridTests(TestCase):
    def test_mercator_round_trip(self):
        self.assertAlmostEqual(y_to_lat(lat_to_y(41.88)), 41.88)

    def test_grid_surrounds_the_route(self):
        grid = build_grid([(30, -100), (31, -99), (32, -98)])
        (south, west), (north, east) = grid["bounds"]

        self.assertTrue(south < 30 and north > 32 and west < -100 and east > -98)

    def test_only_cells_near_the_route_are_used(self):
        points = [(30 + i * 0.1, -100 + i * 0.1) for i in range(51)]
        grid = build_grid(points)

        self.assertLess(len(grid["cells"]), grid["rows"] * grid["cols"] / 2)
