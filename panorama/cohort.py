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
    def select(cls, corpus, regional=False, shifted=False):
        require(not (shifted and regional), "conflicting cohorts")
        groups = [
            [r for r in corpus.splits[s] if not regional or CONTINENTS[r.country] == "Europe"]
            for s in ("train", "calibration", "test")
        ]
        if shifted:
            # Keep the frozen split assignment. Hold out a capture domain and
            # a compass sector jointly, without using either as a model input.
            def withheld(row):
                return row.domain == "other" or 225 <= row.heading < 315

            train = [r for r in groups[0] if not withheld(r)]
            countries = {r.country for r in train}
            calibration = [r for r in groups[1] if not withheld(r) and r.country in countries]
            test = [r for r in groups[2] if r.domain == "other" and 225 <= r.heading < 315]
            groups = [train, calibration, test]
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
