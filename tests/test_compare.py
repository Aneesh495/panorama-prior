import unittest

from panorama.compare import equivalent


class Comparison(unittest.TestCase):
    def test_exact_types(self):
        self.assertFalse(equivalent({"round": 1}, {"round": True}))
        self.assertFalse(equivalent({"value": 0.1}, {"value": 0.11}))
        self.assertTrue(equivalent([0.1 + 0.2], [0.3]))
        self.assertTrue(equivalent([1.0, 0.0], [1, 0]))
        self.assertFalse(equivalent(1.0, True))
