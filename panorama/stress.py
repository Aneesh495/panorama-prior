from itertools import combinations

import numpy as np
from PIL import Image

from .borders import proximity
from .checkpoint import restore
from .corpus import DATA
from .features import Batch
from .metrics import metrics
from .ocr import WIDTH
from .pixels import encode
from .predict import Atlas
from .storage import hash_bytes
from .vision import describe


def controls(left, right):
    a = np.asarray(left)
    b = np.asarray(right)
    checker = np.indices(a.shape[:2]).sum(axis=0) % 2
    return {
        "blank": Image.new("RGB", left.size, "gray"),
        "shuffled": Image.fromarray(
            a.reshape(30, 15, 40, 20, 3)[::-1, :, ::-1, :, :].reshape(a.shape)
        ),
        "mixed": Image.fromarray(np.where(checker[:, :, None] == 0, a, b)),
        "inverted": Image.fromarray(a[::-1]),
    }


def roads(corpus):
    rows = corpus.splits["test"]
    signals = []
    for r in rows:
        _, cue = describe(corpus.pixels(r.pixels[0]))
        signals.append(cue[48:64])
    pairs = []
    for i, j in combinations(range(len(rows)), 2):
        a, b = rows[i], rows[j]
        if a.country != b.country:
            pairs.append((float(np.linalg.norm(signals[i] - signals[j])), a.id, b.id))
    return [{"delta": delta, "left": a, "right": b} for delta, a, b in sorted(pairs)[:10]]


def stress(corpus, results):
    rows = corpus.splits["test"]
    border = proximity(rows)
    near = {k for k, v in border.items() if v is not None and v <= 10}
    matches = roads(corpus)
    similar = {pair[key] for pair in matches for key in ("left", "right")}
    a, b = rows[0], next(r for r in rows if r.country == "AU")
    rendered = controls(corpus.pixels(a.pixels[0]), corpus.pixels(b.pixels[0]))
    batch = Batch.from_images(rendered.values(), [np.zeros(WIDTH)] * len(rendered))
    cases = {}
    for key in ("full-17", "full-41", "full-89"):
        model = restore(DATA / "model" / f"{key}.npz", corpus)
        atlas = Atlas(model.net.tree.places)
        mass, novelty = model.predict(batch)
        guesses = {
            name: atlas.estimate(mass[i], novelty[i], model.threshold)
            for i, name in enumerate(rendered)
        }
        predictions = results[key]["rows"]
        cases[key] = {
            "controls": guesses,
            "near_border": metrics([r for r in predictions if r["id"] in near]),
            "similar_roads": metrics([r for r in predictions if r["id"] in similar]),
        }
    return {
        "border_distance_km": border,
        "road_pairs": matches,
        "control_sources": [a.id, b.id],
        "pixel_hashes": {k: hash_bytes(encode(v)) for k, v in rendered.items()},
        "runs": cases,
    }
