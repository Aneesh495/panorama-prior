import numpy as np

from .calibration import marginal
from .geo import score
from .grid import bounds
from .records import require


class Atlas:
    def __init__(self, places):
        self.places = places
        self.utility = np.array(
            [[score(a.point.distance(b.point)) for b in places] for a in places]
        )
        self.distance = np.array([[a.point.distance(b.point) for b in places] for a in places])

    def estimate(self, mass, novelty=0, limit=None):
        mass = np.asarray(mass, dtype=float)
        require(
            mass.shape == (len(self.places),)
            and np.isfinite(mass).all()
            and mass.min() >= 0
            and abs(mass.sum() - 1) < 1e-8,
            "invalid probability vector",
        )
        countries, totals = marginal(mass[None, :], self.places)
        probabilities = dict(zip(countries, totals[0].tolist(), strict=True))
        country = max(probabilities, key=probabilities.get)
        confidence = probabilities[country]
        index = int(np.argmax(self.utility @ mass))
        chosen = self.places[index]
        uncertainty = np.argsort(self.distance[index])
        radius = self.distance[index, uncertainty[np.searchsorted(mass[uncertainty].cumsum(), 0.8)]]
        candidates = []
        for i, p in enumerate(self.places):
            candidates.append(
                {
                    "country": p.country,
                    "cell": p.region,
                    "lat": p.lat,
                    "lon": p.lon,
                    "bounds": list(bounds(p.region)),
                    "mass": float(mass[i]),
                    "conditional": float(mass[i] / probabilities[p.country])
                    if probabilities[p.country]
                    else 0,
                }
            )
        return {
            "lat": chosen.lat,
            "lon": chosen.lon,
            "country": country,
            "confidence": confidence,
            "expected_points": float(self.utility[index] @ mass),
            "radius80_km": float(radius),
            "nearby_mass": float(mass[self.distance[index] <= 250].sum()),
            "ood": bool(limit is not None and novelty > limit),
            "novelty": float(novelty),
            "threshold": limit,
            "abstain": bool(confidence < 0.4 or (limit is not None and novelty > limit)),
            "countries": probabilities,
            "candidates": candidates,
        }


def fuse(mass):
    # Paired views share scenery and camera. Average instead of multiplying
    # dependent evidence and manufacturing certainty.
    require(1 <= len(mass) <= 2, "one or two declared views required")
    return mass.mean(0)
