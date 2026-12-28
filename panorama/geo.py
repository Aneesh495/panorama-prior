"""Coordinates are latitude first, in decimal degrees."""

from dataclasses import dataclass
from math import atan2, cos, exp, isfinite, radians, sin, sqrt

RADIUS_KM = 6371.0088
RULE = "atlas.world.v1"


@dataclass(frozen=True, slots=True)
class Point:
    lat: float
    lon: float

    def __post_init__(self):
        if any(type(n) not in (int, float) or not isfinite(n) for n in (self.lat, self.lon)):
            raise ValueError("finite coordinates required")
        if abs(self.lat) > 90 or abs(self.lon) > 180:
            raise ValueError("coordinate outside Earth")

    def distance(self, other: "Point") -> float:
        a, b = radians(self.lat), radians(other.lat)
        half = sin((a - b) / 2) ** 2 + cos(a) * cos(b) * sin(radians(self.lon - other.lon) / 2) ** 2
        half = min(1.0, max(0.0, half))
        return 2 * RADIUS_KM * atan2(sqrt(half), sqrt(1 - half))


def score(km: float) -> int:
    if not isfinite(km) or km < 0:
        raise ValueError("invalid distance")
    return int(5000 * exp(-km / 1200) + 0.5)


def evaluate(guess: Point, truth: Point) -> dict:
    km = guess.distance(truth)
    return {"profile": RULE, "km": km, "points": score(km)}
