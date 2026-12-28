import unittest
from math import pi

from panorama.geo import RADIUS_KM, Point, evaluate, score


class Coordinates(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(evaluate(Point(0, 0), Point(0, 0))["points"], 5000)

    def test_dateline_and_poles(self):
        self.assertAlmostEqual(Point(0, -179).distance(Point(0, 179)), 2 * pi * RADIUS_KM / 180)
        self.assertAlmostEqual(Point(90, 12).distance(Point(90, -99)), 0)
        self.assertAlmostEqual(Point(-90, 0).distance(Point(90, 0)), pi * RADIUS_KM)

    def test_invalid(self):
        for value in [91, float("nan"), float("inf"), True]:
            with self.assertRaises(ValueError):
                Point(value, 0)
        with self.assertRaises(ValueError):
            score(-1)
