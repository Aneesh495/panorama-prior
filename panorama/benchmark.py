from .analysis import comparisons
from .baselines import prior, retrieve
from .checkpoint import restore
from .cohort import Cohort
from .corpus import DATA, Corpus
from .features import extract
from .geo import Point, evaluate
from .metrics import report
from .predict import Atlas, fuse
from .storage import digest
from .training import paths


def outcome(row, prediction, views):
    result = evaluate(Point(prediction["lat"], prediction["lon"]), row.point)
    return {
        "id": row.id,
        "views": views,
        "city": row.city,
        "country": row.country,
        "region": row.region,
        "domain": row.domain,
        "orientation": str(int((row.heading + 45) % 360 // 90) * 90),
        "prediction": prediction,
        "correct": prediction["country"] == row.country,
        **result,
    }


def evaluate_model(cohort, batch, index, model):
    atlas = Atlas(cohort.places)
    rows = []
    pairs = []
    query = batch.take([index[k] for r in cohort.test for k in r.pixels])
    mass, novelty = model.predict(query)
    pos = 0
    for row in cohort.test:
        pred = atlas.estimate(mass[pos], novelty[pos], model.threshold)
        rows.append(outcome(row, pred, row.pixels[:1]))
        if len(row.pixels) == 2:
            merged = atlas.estimate(
                fuse(mass[pos : pos + 2]), max(novelty[pos : pos + 2]), model.threshold
            )
            pairs.append(outcome(row, merged, row.pixels))
        pos += len(row.pixels)
    subset = [r for r in rows if r["id"] in {p["id"] for p in pairs}]
    return {
        "rows": rows,
        "metrics": report(rows),
        "paired": pairs,
        "single_on_pairs": report(subset)["overall"],
        "pair_metrics": report(pairs)["overall"],
    }


def benchmark(corpus=None, model_dir=DATA / "model"):
    corpus = corpus or Corpus()
    batch, index = extract(corpus)
    results = {}
    global_set = Cohort.select(corpus)
    regional = Cohort.select(corpus, True)
    shifted = Cohort.select(corpus, shifted=True)
    for mode, seed, path in paths(model_dir):
        model = restore(path, corpus)
        cohort = {"europe": regional, "shift": shifted}.get(mode, global_set)
        run = evaluate_model(cohort, batch, index, model)
        run.update(checkpoint=digest(path), provenance=model.meta)
        if mode == "full":
            run["europe_comparison"] = report(
                [row for row in run["rows"] if row["id"] in {r.id for r in regional.test}]
            )["overall"]
        if mode == "shift":
            base = results[f"full-{seed}"]["rows"]
            run["global_comparison"] = report(
                [row for row in base if row["id"] in {r.id for r in shifted.test}]
            )["overall"]
        results[f"{mode}-{seed}"] = run
    train = batch.take(global_set.views(index, global_set.train))
    test = batch.take(global_set.views(index, global_set.test))
    atlas = Atlas(global_set.places)
    for method, mass in (
        ("prior", prior(global_set, test.size)),
        ("retrieval", retrieve(global_set, train, test)),
    ):
        rows = [
            outcome(row, atlas.estimate(dist), row.pixels[:1])
            for row, dist in zip(global_set.test, mass, strict=True)
        ]
        results[method] = {"rows": rows, "metrics": report(rows)}
    return {
        "schema": "prior.benchmark.v2",
        "audit": corpus.audit,
        "results": results,
        "comparisons": comparisons(results),
    }
