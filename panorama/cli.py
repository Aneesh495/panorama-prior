import argparse
import json
import subprocess
from pathlib import Path

from .benchmark import benchmark
from .corpus import DATA, Corpus
from .game import Game
from .geo import Point, evaluate
from .inference import Predictor
from .ingest import ingest
from .pixels import read, street
from .project import view
from .records import require
from .storage import load, save
from .training import train_all


def parser():
    root = argparse.ArgumentParser(prog="panorama")
    sub = root.add_subparsers(dest="task", required=True)
    check = sub.add_parser("score", help="evaluate an offline guess")
    check.add_argument("guess", nargs=2, type=float, metavar=("LAT", "LON"))
    check.add_argument("truth", nargs=2, type=float, metavar=("LAT", "LON"))
    sub.add_parser("audit")
    sub.add_parser("serve").add_argument("--port", type=int, default=8740)
    manual = sub.add_parser("guess")
    manual.add_argument("images", nargs="+", type=Path)
    manual.add_argument("--ocr", action="store_true")
    manual.add_argument("--yaw", type=float, nargs="+")
    manual.add_argument(
        "--mode", choices=["visual", "full", "europe", "cues", "flat"], default="full"
    )
    imp = sub.add_parser("ingest")
    for name in ("source", "manifest", "dest"):
        imp.add_argument(name, type=Path)
    fit = sub.add_parser("train")
    fit.add_argument("directory", type=Path)
    for name in ("benchmark", "tournament"):
        cmd = sub.add_parser(name)
        cmd.add_argument("out", type=Path)
    for name in ("acceptance", "verify"):
        job = sub.add_parser(name)
        job.add_argument("folder", type=Path)
        job.add_argument("--revision", default="local")
        if name == "verify":
            job.add_argument("--controls", action="store_true")
    replay = sub.add_parser("replay")
    replay.add_argument("path", type=Path)
    return root


def command(a):
    if a.task == "score":
        return evaluate(Point(*a.guess), Point(*a.truth))
    if a.task == "ingest":
        return ingest(a.source, a.manifest, a.dest)
    if a.task == "acceptance":
        from .evidence import capture

        return capture(a.folder, a.revision)
    if a.task == "verify":
        from .verify import controls, verify

        results = verify(a.folder, a.revision)
        if a.controls:
            results["controls"] = controls(a.folder)
        return results
    corpus = Corpus()
    if a.task == "serve":
        from .server import serve

        try:
            serve(a.port, corpus)
        except KeyboardInterrupt:
            return {"status": "stopped"}
    if a.task == "audit":
        return corpus.audit
    if a.task == "train":
        train_all(a.directory, corpus)
        return {"directory": str(a.directory)}
    if a.task == "guess":
        require(len(a.images) <= 2, "maximum two views")
        if a.yaw:
            require(
                len(a.images) == 1 and len(a.yaw) <= 2, "provide one panorama and one or two angles"
            )
            image = read(a.images[0])
            views = [view(image, angle) for angle in a.yaw]
        else:
            views = [street(read(f)) for f in a.images]
        return Predictor(corpus, a.mode).manual(views, a.ocr)
    if a.task == "benchmark":
        data = benchmark(corpus, DATA / "model")
        save(a.out, data)
        return {key: r["metrics"]["overall"] for key, r in data["results"].items()}
    game = Game(corpus)
    if a.task == "tournament":
        results = game.tournament()
        save(a.out, results)
        return {"rounds": len(results), "points": sum(r["result"]["points"] for r in results)}
    if a.task == "replay":
        events = load(a.path)
        if isinstance(events, dict):
            events = [events]
        require(
            isinstance(events, list) and 1 <= len(events) <= len(game.deck), "invalid replay length"
        )
        for event in events:
            game.replay(event)
        return {"verified": len(events)}
    raise ValueError("unknown command")


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        print(json.dumps(command(args), allow_nan=False))
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        subprocess.SubprocessError,
        IndexError,
    ) as exc:
        print(json.dumps({"status": "rejected", "error": type(exc).__name__, "detail": str(exc)}))
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()
