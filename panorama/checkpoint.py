from dataclasses import asdict, dataclass
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from .calibration import distances, novelty, temperature
from .cohort import Cohort
from .fit import fingerprint, train
from .model import Network
from .records import require
from .scale import Scale
from .storage import atomic, digest, load, save

VERSION = "prior.model.v3"


@dataclass
class Fitted:
    net: Network
    scale: Scale
    reference: np.ndarray
    threshold: float
    temperature: float
    meta: dict

    def predict(self, batch):
        logits, (hidden, _, _) = self.net.forward(self.scale.apply(batch))
        return self.net.tree.mass(logits, self.temperature), distances(hidden, self.reference)


def bindings(corpus):
    return {
        "ledger": corpus.audit["ledger_sha256"],
        "ocr": digest(corpus.path / "ocr.json"),
        "rgb": corpus.audit["sources"]["views.rgb"],
        "views": corpus.audit["sources"]["views.json"],
    }


def fit_one(corpus, features, index, mode, seed):
    cohort = Cohort.select(corpus, mode == "europe", mode == "shift")
    train_batch = features.take(cohort.views(index, cohort.train))
    validation = features.take(cohort.views(index, cohort.calibration))
    net, scale, meta = train(train_batch, cohort, mode, seed)
    t, losses = temperature(net, scale.apply(validation), cohort.calibration)
    reference, threshold = novelty(net, scale.apply(train_batch), scale.apply(validation))
    meta.update(
        version=VERSION,
        inputs=bindings(corpus),
        support=[asdict(p) for p in cohort.places],
        temperature=t,
        calibration_losses=losses,
        threshold=threshold,
    )
    return Fitted(net, scale, reference, threshold, t, meta)


def store(model, path: Path):
    arrays = {**model.net.weights, **asdict(model.scale), "reference": model.reference}
    with atomic(path) as fd:
        np.savez_compressed(fd, **arrays)
    save(path.with_suffix(".json"), dict(model.meta, checkpoint=digest(path)))


def restore(path, corpus):
    meta = load(path.with_suffix(".json"))
    require(
        meta["version"] == VERSION and meta["inputs"] == bindings(corpus),
        "checkpoint input mismatch",
    )
    require(
        path.stat().st_size <= 4_000_000 and meta["checkpoint"] == digest(path),
        "checkpoint digest mismatch",
    )
    cohort = Cohort.select(corpus, meta["mode"] == "europe", meta["mode"] == "shift")
    require(meta["support"] == [asdict(p) for p in cohort.places], "checkpoint support mismatch")
    net = Network(cohort.places, meta["mode"], meta["seed"])
    require(fingerprint(net.weights) == meta["initial"], "wrong initialization")
    expected = {k: v.shape for k, v in net.weights.items()}
    expected.update(center=(108,), spread=(108,), rgb=(48,), reference=(len(cohort.train), 64))
    with ZipFile(path) as archive:
        require(
            len(archive.infolist()) == len(expected)
            and sum(i.file_size for i in archive.infolist()) <= 4_000_000,
            "checkpoint exceeds bounds",
        )
    with np.load(path, allow_pickle=False) as arrays:
        require(set(arrays.files) == set(expected), "invalid checkpoint keys")
        for key, shape in expected.items():
            a = arrays[key]
            require(
                a.dtype == np.float64 and a.shape == shape and np.isfinite(a).all(),
                "invalid checkpoint array",
            )
        net.weights = {k: arrays[k] for k in net.weights}
        scale = Scale(arrays["center"], arrays["spread"], arrays["rgb"])
        reference = arrays["reference"]
    require(
        np.all(scale.spread > 0) and fingerprint(net.weights) == meta["final"],
        "invalid model state",
    )
    require(0 < meta["temperature"] <= 12 and 0 < meta["threshold"] < 100, "invalid calibration")
    return Fitted(net, scale, reference, meta["threshold"], meta["temperature"], meta)
