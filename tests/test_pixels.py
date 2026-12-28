import unittest
from io import BytesIO

from PIL import Image, PngImagePlugin

from panorama.pixels import PixelError, decode, encode


class Pixels(unittest.TestCase):
    def test_metadata_independent(self):
        image = Image.new("RGB", (64, 64), "green")
        tagged = BytesIO()
        info = PngImagePlugin.PngInfo()
        info.add_text("location", "city name")
        image.save(tagged, format="PNG", pnginfo=info)
        raw = encode(decode(tagged.getvalue()))
        self.assertEqual(raw, encode(image))
        self.assertNotIn(b"city name", raw)

    def test_malformed(self):
        for raw in [b"", b"not an image", encode(Image.new("RGB", (10, 12)))]:
            with self.assertRaises(PixelError):
                decode(raw)
