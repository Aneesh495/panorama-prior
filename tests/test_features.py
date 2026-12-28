import unittest

from panorama.corpus import Corpus
from panorama.features import extract


class Extraction(unittest.TestCase):
    def test_frozen_batch(self):
        corpus = Corpus()
        batch, index = extract(corpus)
        self.assertEqual(batch.size, corpus.audit["views"])
        self.assertEqual(batch.text.shape, (len(index), 36))
        self.assertEqual(batch.tokens.shape, (len(index), 96, 48))
