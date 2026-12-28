import argparse
from pathlib import Path

from panorama.checkpoint import restore
from panorama.compare import equivalent
from panorama.corpus import DATA, Corpus
from panorama.records import require
from panorama.training import paths, train_all


def reproduce(folder):
    corpus = Corpus()
    require(not folder.exists(), "use a fresh training destination")
    train_all(folder, corpus)
    checkpoints = list(paths(folder))
    for _, _, path in checkpoints:
        ref = restore(DATA / "model" / path.name, corpus)
        actual = restore(path, corpus)
        for key in (
            "initial",
            "final",
            "loss",
            "steps",
            "temperature",
            "threshold",
            "calibration_losses",
        ):
            require(equivalent(actual.meta[key], ref.meta[key]), f"{path.name} {key} differs")
    print(f"Verified {len(checkpoints)} training trajectories")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    reproduce(parser.parse_args().folder)
