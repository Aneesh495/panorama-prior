"""Independent scalar oracle. Uses unit-vector chord length instead of Haversine."""

import math

from .records import require


def xyz(latitude, longitude):
    a, b = map(math.radians, (latitude, longitude))
    return math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a)


def distance(a, b):
    chord = math.dist(xyz(*a), xyz(*b))
    return 12742.0176 * math.asin(min(chord / 2, 1.0))


def points(km):
    return math.floor(0.5 + 5000 * math.pow(math.e, -km / 1200))


def close(a, b):
    require(
        type(a) in (float, int) and math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-8),
        "independent numeric check failed",
    )


def check_score(result, point, truth):
    km = distance(point, truth)
    require(
        result["profile"] == "atlas.world.v1" and result["points"] == points(km),
        "incorrect points or profile",
    )
    close(result["km"], km)


def check_mass(prediction):
    candidates = prediction["candidates"]
    country = {}
    expected = []
    for cell in candidates:
        weight = cell["mass"]
        require(0 <= weight <= 1, "invalid probability")
        key = cell["country"]
        country[key] = country.get(key, 0.0) + weight
    close(sum(country.values()), 1)
    require(set(country) == set(prediction["countries"]), "country support mismatch")
    for key, value in country.items():
        close(prediction["countries"][key], value)
    require(
        prediction["country"] == max(sorted(country), key=country.get), "incorrect country decision"
    )
    close(prediction["confidence"], max(country.values()))
    for cell in candidates:
        key = cell["country"]
        close(cell["conditional"], cell["mass"] / country[key] if country[key] else 0)
        origin = cell["lat"], cell["lon"]
        expected.append(
            sum(
                other["mass"] * points(distance(origin, (other["lat"], other["lon"])))
                for other in candidates
            )
        )
    best = candidates[expected.index(max(expected))]
    require(
        (prediction["lat"], prediction["lon"]) == (best["lat"], best["lon"]),
        "incorrect utility decision",
    )
    close(prediction["expected_points"], max(expected))
    distances = sorted(
        (distance((best["lat"], best["lon"]), (c["lat"], c["lon"])), c["mass"]) for c in candidates
    )
    close(prediction["nearby_mass"], sum(p for d, p in distances if d <= 250))
    total = 0
    for d, p in distances:
        total += p
        if total >= 0.8:
            close(prediction["radius80_km"], d)
            break
    ood = prediction["threshold"] is not None and prediction["novelty"] > prediction["threshold"]
    require(
        prediction["ood"] == ood and prediction["abstain"] == (max(country.values()) < 0.4 or ood),
        "invalid abstention",
    )
