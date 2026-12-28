from dataclasses import dataclass

import numpy as np

from .features import Batch


@dataclass(frozen=True)
class Scale:
    center: np.ndarray
    spread: np.ndarray
    rgb: np.ndarray

    @classmethod
    def fit(cls, train):
        return cls(
            train.cues.mean(0), np.maximum(train.cues.std(0), 0.012), train.tokens.mean((0, 1))
        )

    def apply(self, batch):
        return Batch(
            (batch.tokens - self.rgb) * 3,
            np.clip((batch.cues - self.center) / self.spread, -4, 4),
            batch.text,
        )
