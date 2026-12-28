import unittest

import numpy as np

from panorama.corpus import Corpus
from panorama.features import extract
from panorama.storage import hash_bytes


class Extraction(unittest.TestCase):
    def test_frozen_batch(self):
        corpus = Corpus()
        batch, index = extract(corpus)
        self.assertEqual(batch.size, corpus.audit["views"])
        self.assertEqual(batch.text.shape, (len(index), 36))
        self.assertEqual(batch.tokens.shape, (len(index), 96, 48))
        # Pin the descriptor output used to fit the models. This catches
        # cross-CPU octant changes before the release build starts.
        values = np.rint(batch.cues * 1e10).astype("<i8")
        self.assertEqual(
            hash_bytes(values.tobytes()),
            "a131b5811592e06f24f6d42d3390c8ce150ad4a795eb7335e6cf860738002dbb",
        )
