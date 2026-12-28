import unittest

from panorama.cohort import Cohort
from panorama.corpus import Corpus


class Shift(unittest.TestCase):
    def test_domain_orientation(self):
        cohort = Cohort.select(Corpus(), shifted=True)
        self.assertEqual(
            [len(group) for group in (cohort.train, cohort.calibration, cohort.test)], [82, 10, 19]
        )
        for row in cohort.train + cohort.calibration:
            self.assertNotEqual(row.domain, "other")
            self.assertFalse(225 <= row.heading < 315)
        for row in cohort.test:
            self.assertEqual(row.domain, "other")
            self.assertTrue(225 <= row.heading < 315)
