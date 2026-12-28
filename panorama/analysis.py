"""Compare results on common captures. Never resample adjacent frames independently."""

from collections import defaultdict

import numpy as np

from .fit import SEEDS
from .records import require


def differences(first, second):
    before = {row["id"]: row for row in first}
    grouped = defaultdict(list)
    for after in second:
        row = before[after["id"]]
        require(
            row["city"] == after["city"] and row["country"] == after["country"],
            "unpaired observations",
        )
        grouped[row["city"]].append(
            (row["km"], after["km"], int(row["correct"]), int(after["correct"]))
        )
    require(grouped, "empty comparison")
    groups = [np.asarray(grouped[key]) for key in sorted(grouped)]

    def delta(items):
        data = np.concatenate(items)
        return [
            float(np.median(data[:, 1]) - np.median(data[:, 0])),
            float((data[:, 3] - data[:, 2]).mean()),
        ]

    observed = delta(groups)
    # A two-city sample is descriptive. The intervals are conditional on
    # the frozen cities and do not estimate nationwide generalization.
    rng = np.random.default_rng(2026)
    samples = np.array(
        [
            delta([groups[i] for i in selection])
            for selection in rng.integers(len(groups), size=(1000, len(groups)))
        ]
    )
    bounds = np.quantile(samples, [0.025, 0.975], axis=0).T
    return {
        "cities": len(groups),
        "n": len(second),
        "median_km_delta": observed[0],
        "accuracy_delta": observed[1],
        "median_km_interval": bounds[0].tolist(),
        "accuracy_interval": bounds[1].tolist(),
        "resamples": len(samples),
    }


def selective(rows):
    curve = []
    for threshold in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
        kept = [
            r
            for r in rows
            if r["prediction"]["confidence"] >= threshold and not r["prediction"]["ood"]
        ]
        curve.append(
            {
                "threshold": threshold,
                "n": len(kept),
                "coverage": len(kept) / len(rows),
                "country_accuracy": sum(r["correct"] for r in kept) / len(kept) if kept else None,
                "median_km": float(np.median([r["km"] for r in kept])) if kept else None,
            }
        )
    return curve


def comparisons(results):
    output = {}
    for seed in SEEDS:
        full = results[f"full-{seed}"]
        base = full["rows"]
        output[str(seed)] = {
            "paired": differences(base, full["paired"]),
            "cues": differences(results[f"visual-{seed}"]["rows"], results[f"cues-{seed}"]["rows"]),
            "ocr": differences(results[f"cues-{seed}"]["rows"], base),
            "regional": differences(base, results[f"europe-{seed}"]["rows"]),
            "shift": differences(base, results[f"shift-{seed}"]["rows"]),
            "prior": differences(results["prior"]["rows"], base),
        }
    return {
        "paired_differences": output,
        "selective": {key: selective(r["rows"]) for key, r in results.items()},
    }
