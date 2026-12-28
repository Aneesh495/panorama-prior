import unittest

from panorama.geo import Point
from panorama.grid import bounds, cell


class Grid(unittest.TestCase):
    def test_dateline(self):
        self.assertEqual(cell(Point(90, 180)), cell(Point(90, -180)))
        self.assertEqual(bounds(cell(Point(-90, -180)))[0], -90)

    def test_contains(self):
        p = Point(45.5, -10)
        s, w, n, e = bounds(cell(p))
        self.assertTrue(s <= p.lat <= n and w <= p.lon <= e)
        with self.assertRaises(ValueError):
            bounds("8/0/512")
