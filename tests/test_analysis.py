import unittest

from panorama.analysis import differences, selective


class Comparisons(unittest.TestCase):
    def test_paired(self):
        rows = [
            {
                "id": "one",
                "city": "Paris",
                "country": "FR",
                "correct": False,
                "km": 500,
                "prediction": {"confidence": 0.45, "ood": False},
            },
            {
                "id": "two",
                "city": "Paris",
                "country": "FR",
                "correct": True,
                "km": 100,
                "prediction": {"confidence": 0.75, "ood": True},
            },
        ]
        d = differences(rows, [dict(rows[0], km=10, correct=True)])
        self.assertEqual(d["median_km_interval"], [-490, -490])
        self.assertEqual(d["accuracy_delta"], 1)
        self.assertEqual(selective(rows)[3]["n"], 1)
        self.assertIsNone(selective(rows)[4]["median_km"])
