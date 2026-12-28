"""These records belong to the evaluator, outside the pixel encoder."""

import re
from dataclasses import dataclass, fields
from datetime import date

from .geo import Point
from .grid import cell

SCHEMA = "prior.corpus.v1"
POLICY = "kartaview.cc-by-sa-4.0.v1"
LICENSE = "https://creativecommons.org/licenses/by-sa/4.0/"
TERMS = "https://kartaview.org/terms"
SPLITS = ("train", "calibration", "test")
CONTINENTS = {
    "FR": "Europe",
    "BE": "Europe",
    "DE": "Europe",
    "GB": "Europe",
    "NL": "Europe",
    "AU": "Oceania",
    "US": "North America",
    "BR": "South America",
    "JP": "Asia",
    "ID": "Asia",
}


def capture_domain(upload):
    if upload == "Android":
        return "Android"
    if upload.startswith("iPhone"):
        return "iOS"
    return "other"


class ContractError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise ContractError(message)


def digest_ok(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value) is not None


@dataclass(frozen=True, slots=True)
class Capture:
    id: str
    sequence: str
    index: int
    contributor: str
    city: str
    country: str
    day: str
    lat: float
    lon: float
    heading: float
    domain: str
    projection: str
    original: str
    source: str
    split: str
    pixels: list[str]
    policy: str = POLICY

    @property
    def point(self):
        return Point(self.lat, self.lon)

    @property
    def region(self):
        return cell(self.point)

    @property
    def credit(self):
        return f"KartaView contributor {self.contributor} · sequence {self.sequence} / frame {self.index}"

    @property
    def link(self):
        return f"https://kartaview.org/details/{self.sequence}/{self.index}"

    def validate(self):
        require(self.policy == POLICY, "unknown image policy")
        require(self.split in SPLITS and self.country in CONTINENTS, "invalid split or label")
        for v in (self.id, self.sequence, self.contributor):
            require(isinstance(v, str) and re.fullmatch("[1-9][0-9]{0,17}", v), "invalid source id")
        require(type(self.index) is int and self.index >= 0, "invalid sequence index")
        require(
            isinstance(self.city, str) and re.fullmatch("[A-Za-z ]{2,48}", self.city),
            "invalid city",
        )
        require(date.fromisoformat(self.day).isoformat() == self.day, "invalid capture date")
        require(type(self.heading) in (float, int) and 0 <= self.heading < 360, "invalid heading")
        require(self.domain in ("Android", "iOS", "other"), "invalid domain")
        require(self.projection in ("PLANE", "SPHERE"), "invalid projection")
        require(digest_ok(self.original), "missing original digest")
        require(
            re.fullmatch(r"https://cdn\.kartaview\.org/pr:sharp/[a-zA-Z0-9_-]+", self.source),
            "unapproved image origin",
        )
        require(
            type(self.pixels) is list
            and len(self.pixels) == (2 if self.projection == "SPHERE" else 1),
            "incorrect view count",
        )
        require(
            all(map(digest_ok, self.pixels)) and len(set(self.pixels)) == len(self.pixels),
            "invalid raster digests",
        )
        Point(self.lat, self.lon)
        return self

    @classmethod
    def parse(cls, record):
        require(
            type(record) is dict and set(record) == {f.name for f in fields(cls)},
            "unexpected fields",
        )
        return cls(**record).validate()
