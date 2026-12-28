from pathlib import Path

from .checkpoint import fit_one, restore, store
from .corpus import Corpus
from .features import extract
from .fit import SEEDS
from .model import MODES
from .records import require


def paths(root):
    for mode in MODES:
        for seed in SEEDS:
            yield mode, seed, root / f"{mode}-{seed}.npz"


def train_all(root: Path, corpus=None):
    corpus = corpus or Corpus()
    batch, index = extract(corpus)
    for mode, seed, path in paths(root):
        if path.exists() and path.with_suffix(".json").exists():
            model = restore(path, corpus)
            require(
                model.meta["mode"] == mode and model.meta["seed"] == seed, "wrong checkpoint name"
            )
        else:
            model = fit_one(corpus, batch, index, mode, seed)
            store(model, path)
            restore(path, corpus)
        print(
            mode,
            seed,
            model.meta["steps"],
            round(model.meta["loss"][-1], 5),
            model.temperature,
            flush=True,
        )
