import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
from test_records import capture

from panorama.audit import check_groups, check_pixels
from panorama.pixels import SIZE, encode
from panorama.records import ContractError
from panorama.storage import hash_bytes


class Audit(unittest.TestCase):
    def test_leakage(self):
        a = capture()
        b = replace(
            a,
            id="12",
            sequence="10",
            contributor="8",
            city="Berlin",
            country="DE",
            lat=52,
            lon=13,
            day="2024-01-01",
            original="c" * 64,
            pixels=["d" * 64],
            split="train",
        )
        self.assertGreater(check_groups([a, b]), 500)
        for key in ["contributor", "day", "city", "sequence", "original", "pixels", "id"]:
            with self.assertRaises(ContractError):
                check_groups([a, replace(b, **{key: getattr(a, key)})])
        with self.assertRaises(ContractError):
            check_groups([a, replace(b, lat=48.81, lon=2.32)])

    def test_metadata(self):
        with TemporaryDirectory() as p:
            image = Image.new("RGB", SIZE)
            path = Path(p) / "photo.jpg"
            image.save(path, exif=b"Exif\0\0hidden")
            with self.assertRaises(ContractError):
                check_pixels(path, hash_bytes(path.read_bytes()))
            raw = encode(image)
            path.write_bytes(raw)
            self.assertEqual(check_pixels(path, hash_bytes(raw)), 0)
