import unittest

from panorama.geo import Point, evaluate
from panorama.oracle import check_score
from panorama.records import ContractError


class Oracle(unittest.TestCase):
    def test_independent(self):
        a, b = Point(45, 10), Point(-11, -120)
        result = evaluate(a, b)
        check_score(result, (45, 10), (-11, -120))
        result["km"] += 1
        with self.assertRaises(ContractError):
            check_score(result, (45, 10), (-11, -120))
