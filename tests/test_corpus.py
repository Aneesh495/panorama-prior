import unittest
from dataclasses import replace

from panorama.corpus import Corpus
from panorama.records import ContractError
from panorama.rights import check_rights


class Dataset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = Corpus()

    def test_groups(self):
        self.assertEqual(len(self.data.rows), 231)
        self.assertGreater(self.data.audit["min_cross_split_km"], 25)
        self.assertGreater(self.data.audit["min_cross_split_dhash"], 5)

    def test_tampering(self):
        rows = list(self.data.rows)
        rows[0] = replace(rows[0], contributor="123")
        with self.assertRaises(ContractError):
            check_rights(self.data.path, rows)
        rows[0] = replace(self.data.rows[0], domain="iOS")
        with self.assertRaises(ContractError):
            check_rights(self.data.path, rows)
