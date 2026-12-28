"""A round is stateless until it is submitted. The client is never trusted for scores."""

from dataclasses import asdict

from .compare import equivalent
from .geo import Point, evaluate
from .inference import Gallery
from .records import LICENSE, require
from .storage import hash_bytes

VERSION = "atlas.round.v1"


class Game:
    def __init__(self, corpus):
        self.gallery = Gallery(corpus)
        self.corpus = corpus
        # A reproducible order independent of the city-sorted source ledger.
        self.deck = sorted(
            corpus.splits["test"], key=lambda r: hash_bytes(("atlas.v1:" + r.id).encode())
        )
        self.corpus_id = corpus.audit["ledger_sha256"]

    def row(self, index):
        require(type(index) is int and 0 <= index < len(self.deck), "invalid round")
        return self.deck[index]

    def scene(self, index, count=1):
        row = self.row(index)
        model = self.gallery.guess(row, count)
        return {
            "index": index,
            "total": len(self.deck),
            "available": len(row.pixels),
            "pixels": row.pixels[:count],
            "prediction": model,
            "credit": row.credit,
            "source": row.link,
            "license": LICENSE,
        }

    def submit(self, index, count, point, player="human"):
        scene = self.scene(index, count)
        row = self.row(index)
        require(player in ("human", "model"), "unknown player")
        model = scene["prediction"]
        if player == "model":
            point = Point(model["lat"], model["lon"])
        return {
            "version": VERSION,
            "corpus": self.corpus_id,
            "scene": scene,
            "player": player,
            "guess": asdict(point),
            "truth": asdict(row.point),
            "city": row.city,
            "country": row.country,
            "region": row.region,
            "result": evaluate(point, row.point),
        }

    def replay(self, event):
        scene = event["scene"]
        restored = self.submit(
            scene["index"], len(scene["pixels"]), Point(**event["guess"]), event["player"]
        )
        require(equivalent(restored, event), "replay mismatch")
        return restored

    def tournament(self):
        return [self.submit(i, 1, None, "model") for i in range(len(self.deck))]
