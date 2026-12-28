from dataclasses import dataclass

import numpy as np

from .geo import Point
from .records import CONTINENTS, require


@dataclass(frozen=True)
class Place:
    country: str
    region: str
    lat: float
    lon: float

    @property
    def point(self):
        return Point(self.lat, self.lon)

    @property
    def continent(self):
        return CONTINENTS[self.country]

    @property
    def key(self):
        return self.country, self.region


def support(rows):
    groups = {}
    for row in rows:
        require(row.split == "train", "non-training observation in support")
        groups.setdefault((row.country, row.region), []).append(row.point)
    places = []
    for (country, region), points in sorted(groups.items()):
        # A medoid is a real observed place, including near the antimeridian.
        center = min(points, key=lambda p: sum(p.distance(q) for q in points))
        places.append(Place(country, region, center.lat, center.lon))
    return places


def softmax(x):
    weights = np.exp(x - x.max(axis=1, keepdims=True))
    return weights / weights.sum(axis=1, keepdims=True)


class Tree:
    def __init__(self, places, flat=False):
        self.places = places
        self.keys = [p.key for p in places]
        require(len(set(self.keys)) == len(places) and len(places) > 0, "bad geographic support")
        paths = [(p.continent, p.country, p.region) if not flat else (p.key,) for p in places]
        self.groups = []
        self.routes = []
        self.size = 0
        for depth in range(len(paths[0])):
            for prefix in sorted({p[:depth] for p in paths}):
                indices = [i for i, p in enumerate(paths) if p[:depth] == prefix]
                branches = sorted({paths[i][depth] for i in indices})
                if len(branches) == 1:
                    continue
                route = np.full(len(places), -1, dtype=int)
                for i in indices:
                    route[i] = branches.index(paths[i][depth])
                self.routes.append(route)
                self.groups.append(slice(self.size, self.size + len(branches)))
                self.size += len(branches)

    def mass(self, logits, temperature=1):
        mass = np.ones((len(logits), len(self.places)))
        for section, route in zip(self.groups, self.routes, strict=True):
            probs = softmax(logits[:, section] / temperature)
            mask = route >= 0
            mass[:, mask] *= probs[:, route[mask]]
        return mass

    def gradient(self, logits, labels):
        result = np.zeros_like(logits)
        for section, route in zip(self.groups, self.routes, strict=True):
            child = route[labels]
            active = child >= 0
            probs = softmax(logits[active, section])
            probs[np.arange(len(probs)), child[active]] -= 1
            result[active, section] = probs
        return result / len(labels)
