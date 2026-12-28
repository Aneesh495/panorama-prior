import unittest

import numpy as np
from PIL import Image

from panorama.vision import describe


class Vision(unittest.TestCase):
    def test_shapes(self):
        patches, cues = describe(Image.new("RGB", (64, 64), "green"))
        self.assertEqual(patches.shape, (96, 48))
        self.assertEqual(cues.shape, (108,))
        self.assertTrue(np.isfinite(cues).all())
        self.assertGreater(cues[0], 0)
        self.assertEqual(cues[16], 0)
