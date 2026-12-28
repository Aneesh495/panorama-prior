import unittest

from panorama.borders import borders, distance
from panorama.geo import Point


class Borders(unittest.TestCase):
    def test_distance(self):
        self.assertAlmostEqual(distance(Point(1, 0), [[(-1, 0), (1, 0)]]), 111.195, places=2)
        self.assertAlmostEqual(distance(Point(0, 2), [[(-1, 0), (1, 0)]]), 111.195, places=2)
        self.assertLess(distance(Point(48.57, 7.76), borders()["FR"]), 10)
