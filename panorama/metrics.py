import numpy as np

from .records import CONTINENTS


def metrics(rows):
    errors = np.array([r["km"] for r in rows])
    confidence = np.array([r["prediction"]["confidence"] for r in rows])
    correct = np.array([r["correct"] for r in rows])
    kept = np.array([not r["prediction"]["abstain"] for r in rows])
    radius = np.array([r["prediction"]["radius80_km"] for r in rows])
    bins = []
    ece = 0.0
    for i in range(10):
        mask = np.minimum(9, (confidence * 10).astype(int)) == i
        if mask.any():
            mean = float(confidence[mask].mean())
            accuracy = float(correct[mask].mean())
            ece += mask.mean() * abs(accuracy - mean)
            bins.append(
                {"decile": i, "count": int(mask.sum()), "confidence": mean, "accuracy": accuracy}
            )
    return {
        "n": len(rows),
        "median_km": float(np.median(errors)),
        "p90_km": float(np.percentile(errors, 90)),
        "p95_km": float(np.percentile(errors, 95)),
        "mean_km": float(errors.mean()),
        "max_km": float(errors.max()),
        "country_accuracy": float(correct.mean()),
        "continent_accuracy": float(
            np.mean(
                [CONTINENTS[r["country"]] == CONTINENTS[r["prediction"]["country"]] for r in rows]
            )
        ),
        "within_250km": float((errors <= 250).mean()),
        "radius80_coverage": float((errors <= radius).mean()),
        "mean_points": float(np.mean([r["points"] for r in rows])),
        "ece": float(ece),
        "bins": bins,
        "brier": float(
            np.mean(
                [
                    sum(
                        (p - (key == r["country"])) ** 2
                        for key, p in r["prediction"]["countries"].items()
                    )
                    for r in rows
                ]
            )
        ),
        "ood": sum(r["prediction"]["ood"] for r in rows),
        "coverage": float(kept.mean()),
        "kept_accuracy": float(correct[kept].mean()) if kept.any() else None,
        "kept_median_km": float(np.median(errors[kept])) if kept.any() else None,
    }


def report(rows):
    out = {"overall": metrics(rows)}
    for key in ("country", "city", "domain", "orientation", "region"):
        out[key] = {
            group: metrics([r for r in rows if r[key] == group])
            for group in sorted({r[key] for r in rows})
        }
    return out
