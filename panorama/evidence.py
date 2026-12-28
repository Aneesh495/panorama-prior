"""Build an acceptance bundle atomically. Source hashes are rooted in the installed package."""

import platform
import resource
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import __version__ as pillow

from .benchmark import benchmark
from .corpus import Corpus
from .game import Game
from .records import require
from .storage import digest, save
from .stress import stress
from .validation import verify_game, verify_runs

PACKAGE = Path(__file__).parent
SCHEMA = "prior.evidence.v1"
SCOPE = {
    "standalone": {"mode": "atlas.world.v1", "status": "measured", "views": "KartaView"},
    "geoguessr": {
        "mode": None,
        "status": "blocked",
        "reason": "No documented private research authorization or permitted session",
        "receipts": [],
    },
}
FILES = ("benchmark.json", "tournament.json", "stress.json", "scope.json", "execution.json")


def sources():
    return {
        str(p.relative_to(PACKAGE)): digest(p)
        for p in sorted(PACKAGE.rglob("*"))
        if p.is_file()
        and p.suffix
        in {".py", ".html", ".css", ".js", ".md", ".txt", ".json", ".jpg", ".npz", ".rgb"}
    }


def manifest(folder, revision):
    return {
        "schema": SCHEMA,
        "revision": revision,
        "sources": sources(),
        "files": {key: digest(folder / key) for key in FILES},
    }


def capture(folder, revision="local"):
    require(not folder.exists(), "destination already exists")
    require(
        revision == "local"
        or len(revision) == 40
        and all(c in "0123456789abcdef" for c in revision),
        "invalid source revision",
    )
    started = time.monotonic()
    corpus = Corpus()
    result = benchmark(corpus)
    game = Game(corpus)
    tournament = game.tournament()
    cases = stress(corpus, result["results"])
    total = verify_runs(corpus, result)
    rounds = verify_game(game, tournament)
    execution = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pillow": pillow,
        "system": platform.system(),
        "machine": platform.machine(),
        "judgments": total,
        "rounds": rounds,
        "points": sum(e["result"]["points"] for e in tournament),
        "runtime_seconds": time.monotonic() - started,
        "peak_rss_bytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        * (1 if sys.platform == "darwin" else 1024),
    }
    folder.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder.parent) as tmp:
        output = Path(tmp) / "report"
        output.mkdir()
        for key, data in zip(FILES, (result, tournament, cases, SCOPE, execution), strict=True):
            save(output / key, data)
        save(output / "manifest.json", manifest(output, revision))
        output.rename(folder)
    return execution
