import unittest

from PIL import Image

from panorama.pixels import PixelError
from panorama.project import view


class Projection(unittest.TestCase):
    def test_wrap(self):
        im = Image.new("RGB", (256, 128), "blue")
        im.paste("red", (64, 0, 192, 128))
        self.assertEqual(view(im, 0).getpixel((400, 225)), (255, 0, 0))
        self.assertEqual(view(im, 180).getpixel((400, 225)), (0, 0, 255))
        self.assertEqual(view(im, -180).tobytes(), view(im, 180).tobytes())

    def test_plane(self):
        with self.assertRaises(PixelError):
            view(Image.new("RGB", (100, 100)), 0)
