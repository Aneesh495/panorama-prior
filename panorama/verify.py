from math import isfinite
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory

from .benchmark import benchmark
from .compare import equivalent
from .corpus import Corpus
from .evidence import FILES, SCOPE, manifest
from .game import Game
from .records import ContractError, require
from .storage import load, save
from .stress import stress
from .validation import verify_game, verify_runs


def verify(folder, revision=None, rerun=True):
    bound = load(folder / "manifest.json")
    require(
        {p.name for p in folder.iterdir()} == set(FILES) | {"manifest.json"},
        "unexpected evidence files",
    )
    require(revision is None or revision == bound["revision"], "incorrect source revision")
    require(bound == manifest(folder, bound["revision"]), "source or evidence digest mismatch")
    require(load(folder / "scope.json") == SCOPE, "unverified target receipt")
    corpus = Corpus()
    game = Game(corpus)
    events = load(folder / "tournament.json")
    rounds = verify_game(game, events)
    result = load(folder / "benchmark.json")
    total = verify_runs(corpus, result)
    execution = load(folder / "execution.json")
    require(
        set(execution)
        == {
            "python",
            "numpy",
            "pillow",
            "system",
            "machine",
            "judgments",
            "rounds",
            "points",
            "runtime_seconds",
            "peak_rss_bytes",
        },
        "invalid execution schema",
    )
    require(
        all(type(execution[k]) is int for k in ("judgments", "points", "rounds", "peak_rss_bytes")),
        "invalid execution counters",
    )
    require(
        0 < execution["peak_rss_bytes"] < 5_000_000_000
        and isfinite(execution["runtime_seconds"])
        and execution["runtime_seconds"] > 0,
        "invalid resource report",
    )
    require(
        execution["rounds"] == rounds
        and execution["judgments"] == total
        and execution["points"] == sum(e["result"]["points"] for e in events),
        "execution counters mismatch",
    )
    if rerun:
        require(equivalent(benchmark(corpus), result), "benchmark inference mismatch")
        require(
            equivalent(stress(corpus, result["results"]), load(folder / "stress.json")),
            "stress replay mismatch",
        )
    return {
        "revision": bound["revision"],
        "judgments": total,
        "rounds": rounds,
        "points": execution["points"],
    }


def mutate(name, record):
    if name == "score":
        record[0]["result"]["points"] += 1
    elif name == "frame":
        record[0]["scene"]["pixels"] = record[1]["scene"]["pixels"]
    elif name == "steps":
        record["results"]["full-17"]["provenance"]["steps"] += 1
    elif name == "mass":
        record["results"]["visual-41"]["rows"][0]["prediction"]["candidates"][0]["mass"] += 0.01
    elif name == "aggregate":
        record["results"]["flat-41"]["metrics"]["overall"]["median_km"] += 1
    elif name == "receipt":
        record["geoguessr"]["receipts"] = [
            {"mode": "private", "host": "simulated", "finished": True}
        ]
    elif name == "resources":
        record["peak_rss_bytes"] = -1
    elif name == "counter":
        record["rounds"] += 1
    elif name == "split":
        record["results"]["full-17"]["rows"][0]["country"] = "FR"
    else:
        raise ValueError("unknown mutation")


def controls(folder):
    cases = {
        "score": "tournament",
        "frame": "tournament",
        "steps": "benchmark",
        "mass": "benchmark",
        "receipt": "scope",
        "aggregate": "benchmark",
        "counter": "execution",
        "resources": "execution",
        "split": "benchmark",
    }
    revision = load(folder / "manifest.json")["revision"]
    findings = {}
    for key, part in cases.items():
        with TemporaryDirectory() as tmp:
            staged = Path(tmp) / "test"
            copytree(folder, staged)
            target = staged / f"{part}.json"
            data = load(target)
            mutate(key, data)
            save(target, data)
            save(staged / "manifest.json", manifest(staged, revision))
            try:
                verify(staged, revision, rerun=False)
            except ContractError as err:
                findings[key] = str(err)
            else:
                raise ContractError(f"accepted modified {key}")
    return findings
