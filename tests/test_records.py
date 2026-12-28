import unittest
from dataclasses import asdict, replace

from panorama.records import Capture, ContractError


def capture():
    return Capture(
        "23",
        "22",
        1,
        "4",
        "Paris",
        "FR",
        "2023-12-31",
        48.8,
        2.3,
        45,
        "Android",
        "PLANE",
        "a" * 64,
        "https://cdn.kartaview.org/pr:sharp/xyz",
        "test",
        ["b" * 64],
    )


class Source(unittest.TestCase):
    def test_policy(self):
        c = capture()
        self.assertEqual(Capture.parse(asdict(c)), c)
        for bad in [
            replace(c, policy="unknown"),
            replace(c, source="https://invalid/"),
            replace(c, projection="SPHERE"),
            replace(c, pixels=["../x"]),
        ]:
            with self.assertRaises(ContractError):
                bad.validate()
        with self.assertRaises(ContractError):
            Capture.parse(dict(asdict(c), foreign=True))
