import hashlib

import numpy as np

from .model import Network
from .records import require
from .scale import Scale

SEEDS = (17, 41, 89)
EPOCHS = 48
BATCH_SIZE = 16


def fingerprint(weights):
    digest = hashlib.sha256()
    for key, value in sorted(weights.items()):
        digest.update(key.encode())
        digest.update(value.astype("<f8").tobytes())
    return digest.hexdigest()


def train(batch, cohort, mode, seed):
    require(type(seed) == int and 0 <= seed < 2**32, "invalid seed")
    scale = Scale.fit(batch)
    inputs = scale.apply(batch)
    labels = cohort.labels()
    network = Network(cohort.places, mode, seed)
    initial = fingerprint(network.weights)
    rng = np.random.default_rng(seed)
    m = {k: np.zeros_like(v) for k, v in network.weights.items()}
    v = {k: np.zeros_like(v) for k, v in network.weights.items()}
    losses = []
    steps = 0
    for epoch in range(EPOCHS):
        order = rng.permutation(len(labels))
        loss_sum = 0
        for start in range(0, len(order), BATCH_SIZE):
            ix = order[start : start + BATCH_SIZE]
            loss, gradient = network.gradient(inputs.take(ix), labels[ix])
            require(np.isfinite(loss), "divergent loss")
            loss_sum += loss * len(ix)
            steps += 1
            for key, param in network.weights.items():
                g = gradient[key] + 0.001 * param
                m[key] = 0.9 * m[key] + 0.1 * g
                v[key] = 0.999 * v[key] + 0.001 * g**2
                param -= (
                    0.002
                    * (m[key] / (1 - 0.9**steps))
                    / (np.sqrt(v[key] / (1 - 0.999**steps)) + 1e-8)
                )
        losses.append(loss_sum / len(order))
    return (
        network,
        scale,
        {
            "initial": initial,
            "final": fingerprint(network.weights),
            "seed": seed,
            "mode": mode,
            "steps": steps,
            "loss": losses,
        },
    )
