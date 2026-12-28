"""Approximate border proximity on a sphere using the Natural Earth 1:110m coastlines."""

from itertools import pairwise

import numpy as np

from .corpus import DATA
from .geo import RADIUS_KM
from .storage import load

NAMES = {
    "DE": "Germany",
    "GB": "United Kingdom",
    "US": "United States of America",
    "AU": "Australia",
    "FR": "France",
    "BR": "Brazil",
    "BE": "Belgium",
    "NL": "Netherlands",
}


def unit(lonlat):
    lon, lat = np.radians(lonlat).T
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], axis=-1)


def segments(geometry):
    coords = geometry["coordinates"]
    polygons = coords if geometry["type"] == "MultiPolygon" else [coords]
    for polygon in polygons:
        ring = polygon[0]
        yield from pairwise(ring)


def distance(point, edges):
    a, b = unit(np.asarray(edges).reshape(-1, 2)).reshape(-1, 2, 3).transpose(1, 0, 2)
    p = unit([point.lon, point.lat])
    normal = np.cross(a, b)
    normal /= np.maximum(1e-14, np.linalg.norm(normal, axis=1, keepdims=True))
    # The perpendicular foot is inside the minor arc only when it lies
    # between the two great circles through the endpoints.
    inside = (np.cross(a, p) * normal).sum(1) >= 0
    inside &= (np.cross(p, b) * normal).sum(1) >= 0
    d = np.arcsin(np.clip(abs(normal @ p), 0, 1))
    endpoints = np.arccos(np.clip(np.maximum(a @ p, b @ p), -1, 1))
    return float(np.where(inside, d, endpoints).min() * RADIUS_KM)


def borders():
    countries = load(DATA / "borders.json")["countries"]
    indices = {}
    for country, name in NAMES.items():
        # Shared line segments exclude coasts. Natural Earth has simplified
        # geometry so proximity is approximate, particularly near enclaves.
        edges = {tuple(sorted((tuple(a), tuple(b)))) for a, b in segments(countries[name])}
        shared = set()
        for other, geom in countries.items():
            if other != name:
                shared.update(tuple(sorted((tuple(a), tuple(b)))) for a, b in segments(geom))
        indices[country] = sorted(edges & shared)
    return indices


def proximity(rows):
    index = borders()
    return {r.id: distance(r.point, index[r.country]) if index[r.country] else None for r in rows}
