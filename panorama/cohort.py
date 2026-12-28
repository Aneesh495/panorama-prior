from dataclasses import dataclass

import numpy as np

from .partition import support
from .records import CONTINENTS, require


@dataclass(frozen=True)
class Cohort:
    train: list
    calibration: list
    test: list
    places: list

    @classmethod
    def select(cls, corpus, regional=False):
        groups = [
            [r for r in corpus.splits[s] if not regional or CONTINENTS[r.country] == "Europe"]
            for s in ("train", "calibration", "test")
        ]
        places = support(groups[0])
        require(
            all(groups)
            and {r.country for r in groups[1] + groups[2]} <= {p.country for p in places},
            "unsupported country",
        )
        return cls(*groups, places)

    def labels(self):
        keys = [p.key for p in self.places]
        return np.array([keys.index((r.country, r.region)) for r in self.train])

    def views(self, index, rows):
        return np.array([index[row.pixels[0]] for row in rows])
