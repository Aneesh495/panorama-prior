from dataclasses import dataclass

import numpy as np

from .checkpoint import restore
from .corpus import DATA
from .features import Batch, text_features
from .fit import SEEDS
from .ocr import WIDTH, recognize
from .predict import Atlas, fuse
from .records import require


@dataclass(frozen=True)
class Observation:
    image: object
    text: np.ndarray


class Predictor:
    def __init__(self, corpus, mode="full", model_dir=DATA / "model"):
        require(mode in ("full", "visual", "cues", "flat", "europe"), "unsupported model")
        self.models = [restore(model_dir / f"{mode}-{seed}.npz", corpus) for seed in SEEDS]
        self.atlas = Atlas(self.models[0].net.tree.places)
        self.mode = mode

    def predict(self, views):
        require(len(views) in (1, 2), "expected one or two views")
        batch = Batch.from_images([v.image for v in views], [v.text for v in views])
        evidence = [model.predict(batch) for model in self.models]
        mass = np.mean([fuse(p) for p, _ in evidence], axis=0)
        novelty = max(
            float(d.max() / m.threshold) for m, (_, d) in zip(self.models, evidence, strict=True)
        )
        return self.atlas.estimate(mass, novelty, 1.0)

    def manual(self, images, ocr=False):
        require(len(images) in (1, 2), "expected one or two images")
        views = [Observation(im, recognize(im) if ocr else np.zeros(WIDTH)) for im in images]
        return {
            "model": self.mode,
            "ocr": ocr,
            "views": len(images),
            "prediction": self.predict(views),
        }


class Gallery:
    def __init__(self, corpus):
        self.corpus = corpus
        self.text = text_features(corpus)
        self.predictor = Predictor(corpus)
        self.cache = {}

    def observe(self, keys):
        views = [Observation(self.corpus.pixels(k), self.text[k]) for k in keys]
        return self.predictor.predict(views)

    def guess(self, row, count):
        require(
            row.split == "test" and type(count) is int and 1 <= count <= len(row.pixels),
            "invalid view selection",
        )
        keys = tuple(row.pixels[:count])
        if keys not in self.cache:
            self.cache[keys] = self.observe(keys)
        return self.cache[keys]
