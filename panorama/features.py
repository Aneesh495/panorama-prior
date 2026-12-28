from dataclasses import dataclass

import numpy as np

from .ocr import ENG, ENGINE, WIDTH
from .records import require
from .storage import load
from .vision import describe


def text_features(corpus):
    data = load(corpus.path / "ocr.json")
    require(data["version"] == ENGINE and data["language"] == ENG, "unknown OCR model")
    require(data["ledger"] == corpus.audit["ledger_sha256"], "OCR ledger mismatch")
    features = data["features"]
    require(
        set(features) == {k for row in corpus.rows for k in row.pixels}, "OCR inventory changed"
    )
    vectors = {k: np.asarray(v, dtype=float) for k, v in features.items()}
    require(
        all(
            v.shape == (WIDTH,) and np.isfinite(v).all() and np.abs(v).max() <= 1
            for v in vectors.values()
        ),
        "invalid OCR features",
    )
    return vectors


@dataclass(frozen=True)
class Batch:
    tokens: np.ndarray
    cues: np.ndarray
    text: np.ndarray

    @classmethod
    def from_images(cls, images, words):
        tokens, cues = zip(*(describe(image) for image in images), strict=True)
        return cls(np.stack(tokens), np.stack(cues), np.stack(list(words)))

    def take(self, index):
        return Batch(self.tokens[index], self.cues[index], self.text[index])

    @property
    def size(self):
        return len(self.tokens)


def extract(corpus):
    text = text_features(corpus)
    keys = [k for row in corpus.rows for k in row.pixels]
    batch = Batch.from_images((corpus.model_image(k) for k in keys), (text[k] for k in keys))
    return batch, {key: index for index, key in enumerate(keys)}
