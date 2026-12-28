"""A small NumPy patch encoder. Gradients for shared filters sum across all patches."""

import numpy as np

from .partition import Tree
from .records import require

MODES = ("full", "visual", "cues", "flat", "europe", "shift")


class Network:
    def __init__(self, places, mode, seed):
        require(mode in MODES, "unknown network")
        self.mode = mode
        self.tree = Tree(places, mode == "flat")
        rng = np.random.default_rng(seed)
        width = (
            32 * 12
            + (108 if mode != "visual" else 0)
            + (36 if mode in ("full", "flat", "europe", "shift") else 0)
        )
        self.weights = {}
        for key, inputs, units in (
            ("patch", 48, 32),
            ("mix", width, 64),
            ("head", 64, self.tree.size),
        ):
            self.weights[key] = rng.normal(0, (2 / inputs) ** 0.5, (inputs, units))
            self.weights[key + "_bias"] = np.zeros(units)

    def fused(self, batch):
        w = self.weights
        embedded = np.tanh(batch.tokens @ w["patch"] + w["patch_bias"])
        pooled = embedded.reshape(batch.size, 4, 2, 3, 4, 32)
        parts = [pooled.mean((2, 4)).reshape(batch.size, -1)]
        if self.mode != "visual":
            parts.append(batch.cues)
        if self.mode in ("full", "flat", "europe", "shift"):
            parts.append(batch.text)
        return np.concatenate(parts, axis=1), embedded

    def forward(self, batch):
        w = self.weights
        features, patch = self.fused(batch)
        hidden = np.tanh(features @ w["mix"] + w["mix_bias"])
        logits = hidden @ w["head"] + w["head_bias"]
        return logits, (hidden, features, patch)

    def gradient(self, batch, labels):
        w = self.weights
        logits, (hidden, features, patch) = self.forward(batch)
        loss = -np.log(self.tree.mass(logits)[np.arange(batch.size), labels]).mean()
        delta = self.tree.gradient(logits, labels)
        grad = {"head": hidden.T @ delta, "head_bias": delta.sum(0)}
        delta = (delta @ w["head"].T) * (1 - hidden**2)
        grad.update(mix=features.T @ delta, mix_bias=delta.sum(0))
        pooled = (delta @ w["mix"].T)[:, :384].reshape(batch.size, 4, 1, 3, 1, 32)
        back = np.broadcast_to(pooled, (batch.size, 4, 2, 3, 4, 32)).reshape(patch.shape) / 8
        delta = back * (1 - patch**2)
        grad["patch"] = batch.tokens.reshape(-1, 48).T @ delta.reshape(-1, 32)
        grad["patch_bias"] = delta.sum((0, 1))
        return float(loss), grad

    def predict(self, batch, temperature):
        return self.tree.mass(self.forward(batch)[0], temperature)
