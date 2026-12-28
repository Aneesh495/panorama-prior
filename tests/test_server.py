import unittest

from panorama.corpus import Corpus
from panorama.game import Game
from panorama.records import ContractError
from panorama.server import Service


class Routes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = Service(Game(Corpus()))

    def test_private(self):
        for path in ["/pixels/../ledger.json", "/data/rights.json", "/scene?round=0&views=9"]:
            with self.assertRaises(ContractError):
                self.app.get(path)

    def test_round(self):
        event = self.app.post("/guess", {"index": 0, "views": 1, "lat": 0, "lon": 0})
        self.assertEqual(event, self.app.post("/replay", event))
        with self.assertRaises(ContractError):
            self.app.post("/guess", {"index": 0, "views": 1, "lat": 0, "lon": 0, "score": 5000})
