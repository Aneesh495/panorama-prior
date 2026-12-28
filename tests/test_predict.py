import unittest

import numpy as np

from panorama.partition import Place
from panorama.predict import Atlas, fuse


class Prediction(unittest.TestCase):
    def test_uncertainty(self):
        a = Atlas(
            [
                Place("FR", "8/2/3", 42, 1),
                Place("FR", "8/2/4", 45, 1),
                Place("US", "8/2/5", 51, -120),
            ]
        )
        result = a.estimate([0.3, 0.3, 0.4], 10, 8)
        self.assertEqual(result["country"], "FR")
        self.assertTrue(result["abstain"])
        self.assertEqual(result["candidates"][0]["conditional"], 0.5)
        self.assertGreater(result["radius80_km"], 1000)
        np.testing.assert_allclose(fuse(np.array([[0.3, 0.7], [0.7, 0.3]])), [0.5, 0.5])
