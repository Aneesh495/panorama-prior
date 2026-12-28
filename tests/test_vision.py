import unittest

import numpy as np
from PIL import Image

from panorama.vision import describe, direction_features


class Vision(unittest.TestCase):
    def test_direction_at_octant_boundaries(self):
        a, b = np.indices((8, 8))
        for order, angle in [
            (-a - b, 1),
            (-a + b, 3),
            (a + b, 5),
            (a - b, 7),
            (a, 5),
            (-a, 2),
            (b, 4),
            (-b, 7),
        ]:
            pixel = np.repeat((order + 30)[..., None], 3, axis=2) / 255
            histogram = direction_features(pixel)
            self.assertEqual(histogram.argmax(), angle)
            self.assertAlmostEqual(histogram[angle], 1.0)

    def test_shapes(self):
        patches, cues = describe(Image.new("RGB", (64, 64), "green"))
        self.assertEqual(patches.shape, (96, 48))
        self.assertEqual(cues.shape, (108,))
        self.assertTrue(np.isfinite(cues).all())
        self.assertGreater(cues[0], 0)
        self.assertEqual(cues[16], 0)
