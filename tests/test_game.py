import json
import unittest

from panorama.corpus import Corpus
from panorama.game import Game
from panorama.geo import Point
from panorama.records import ContractError


class GameTest(unittest.TestCase):
    def test_round(self):
        game = Game(Corpus())
        scene = game.scene(0)
        self.assertNotIn("truth", scene)
        event = game.submit(0, 1, Point(0, 0))
        self.assertEqual(game.replay(json.loads(json.dumps(event))), event)
        event["result"]["points"] += 1
        with self.assertRaises(ContractError):
            game.replay(event)
