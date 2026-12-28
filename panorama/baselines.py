import numpy as np

from .partition import softmax
from .records import CONTINENTS
from .scale import Scale


def prior(cohort, count):
    labels = cohort.labels()
    weights = np.bincount(labels, minlength=len(cohort.places)).astype(float)
    # The empirical continent prior with conditional training frequencies.
    continents = [CONTINENTS[r.country] for r in cohort.train]
    for name in sorted(set(continents)):
        mask = [p.continent == name for p in cohort.places]
        weights[mask] *= continents.count(name) / len(continents) / weights[mask].sum()
    return np.tile(weights, (count, 1))


def retrieve(cohort, train, query):
    scale = Scale.fit(train)

    def vectors(data):
        s = scale.apply(data)
        color = s.tokens.reshape(s.size, 4, 2, 3, 4, 48).mean((2, 4, 5)).reshape(s.size, -1)
        return np.concatenate([s.cues, color, s.text], axis=1)

    bank = vectors(train)
    queries = vectors(query)
    diff = queries[:, None, :] - bank[None, :, :]
    distances = (diff**2).mean(axis=-1)
    nearest = np.argsort(distances, axis=1)[:, :5]
    weights = softmax(-np.take_along_axis(distances, nearest, axis=1) * 4)
    labels = cohort.labels()
    mass = np.zeros((len(queries), len(cohort.places)))
    np.add.at(mass, (np.arange(len(queries))[:, None], labels[nearest]), weights)
    return mass / mass.sum(axis=1, keepdims=True)
