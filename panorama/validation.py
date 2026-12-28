from math import ceil

from .checkpoint import restore
from .cohort import Cohort
from .corpus import DATA
from .fit import BATCH_SIZE, EPOCHS, SEEDS
from .metrics import report
from .model import MODES
from .oracle import check_mass, check_score, close
from .records import require
from .storage import digest


def judge(capture, row, count):
    require(
        row["id"] == capture.id and row["views"] == capture.pixels[:count],
        "incorrect observed views",
    )
    require(
        (row["country"], row["region"], row["city"], row["domain"])
        == (capture.country, capture.region, capture.city, capture.domain),
        "incorrect reference label",
    )
    p = row["prediction"]
    require(row["correct"] == (p["country"] == capture.country), "incorrect accuracy label")
    check_mass(p)
    check_score(row, (p["lat"], p["lon"]), (capture.lat, capture.lon))


def verify_runs(corpus, data):
    require(
        data["schema"] == "prior.benchmark.v1" and data["audit"] == corpus.audit, "wrong corpus"
    )
    keys = {f"{mode}-{seed}" for mode in MODES for seed in SEEDS} | {"prior", "retrieval"}
    require(set(data["results"]) == keys, "missing benchmark")
    total = 0
    for name, run in data["results"].items():
        cohort = Cohort.select(corpus, name.startswith("europe-"), name.startswith("shift-"))
        rows = run["rows"]
        for row, capture in zip(rows, cohort.test, strict=True):
            judge(capture, row, 1)
            total += 1
        require(run["metrics"] == report(rows), "aggregate mismatch")
        close(
            run["metrics"]["overall"]["median_km"],
            sorted(r["km"] for r in rows)[len(rows) // 2]
            if len(rows) % 2
            else sum(sorted(r["km"] for r in rows)[len(rows) // 2 - 1 : len(rows) // 2 + 1]) / 2,
        )
        if name in ("prior", "retrieval"):
            continue
        path = DATA / "model" / f"{name}.npz"
        model = restore(path, corpus)
        meta = run["provenance"]
        require(meta == model.meta and run["checkpoint"] == digest(path), "wrong checkpoint")
        require(
            len(meta["loss"]) == EPOCHS
            and meta["steps"] == EPOCHS * ceil(len(cohort.train) / BATCH_SIZE),
            "invalid training counters",
        )
        pairs = [r for r in cohort.test if len(r.pixels) == 2]
        for row, capture in zip(run["paired"], pairs, strict=True):
            judge(capture, row, 2)
            total += 1
    return total


def verify_game(game, events):
    require(len(events) == len(game.deck), "incomplete tournament")
    for i, (event, row) in enumerate(zip(events, game.deck, strict=True)):
        require(
            event["player"] == "model"
            and event["scene"]["index"] == i
            and event["scene"]["pixels"] == row.pixels[:1],
            "invalid player or round",
        )
        check_score(
            event["result"], (event["guess"]["lat"], event["guess"]["lon"]), (row.lat, row.lon)
        )
        check_mass(event["scene"]["prediction"])
        game.replay(event)
    return len(events)
