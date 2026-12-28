import unittest

from panorama.corpus import Corpus
from panorama.inference import Gallery
from panorama.records import ContractError


class Model(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus = Corpus()
        cls.gallery = Gallery(cls.corpus)

    def test_unseen(self):
        row = next(r for r in self.corpus.splits["test"] if len(r.pixels) == 2)
        for count in (1, 2):
            guess = self.gallery.guess(row, count)
            self.assertAlmostEqual(sum(guess["countries"].values()), 1)
            self.assertAlmostEqual(sum(c["mass"] for c in guess["candidates"]), 1)
        with self.assertRaises(ContractError):
            self.gallery.guess(row, 3)
        with self.assertRaises(ContractError):
            self.gallery.guess(self.corpus.splits["train"][0], 1)
