import unittest

import numpy as np

from panorama.calibration import distances, marginal
from panorama.partition import Place


class Calibration(unittest.TestCase):
    def test_distances(self):
        np.testing.assert_allclose(
            distances(np.array([[0, 0], [3, 4]]), np.array([[0, 0]])), [0, 5]
        )

    def test_country_mass(self):
        places = [Place("FR", "a", 0, 0), Place("FR", "b", 0, 0), Place("DE", "a", 0, 0)]
        keys, p = marginal(np.array([[0.2, 0.3, 0.5]]), places)
        self.assertEqual(keys, ["DE", "FR"])
        np.testing.assert_allclose(p, [[0.5, 0.5]])
