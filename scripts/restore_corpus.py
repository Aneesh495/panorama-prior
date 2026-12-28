"""Rebuild the frozen corpus from the recorded KartaView CDN response bodies."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from panorama.corpus import DATA, Corpus
from panorama.ingest import ingest
from panorama.pixels import MAX_BYTES
from panorama.records import require
from panorama.storage import atomic, digest, load, save


def fetch(url, path, expected):
    if path.exists():
        require(digest(path) == expected, "cached image changed")
        return
    require(
        urlsplit(url).netloc == "cdn.kartaview.org" and url.startswith("https://"), "unknown source"
    )
    request = Request(
        url,
        headers={"User-Agent": "PanoramaPrior/0.1 (https://github.com/Aneesh495/panorama-prior)"},
    )
    with urlopen(request, timeout=15) as response, atomic(path) as fd:
        require(response.url == url, "source redirected")
        data = response.read(MAX_BYTES + 1)
        require(len(data) <= MAX_BYTES, "image too large")
        from panorama.storage import hash_bytes

        require(hash_bytes(data) == expected, "upstream image changed")
        fd.write(data)
    sleep(0.6)


def rebuild(cache, destination):
    corpus = Corpus()
    require(not destination.exists(), "destination exists")
    rights = load(DATA / "rights.json")
    for row, source in zip(corpus.rows, rights["sources"], strict=True):
        path = cache / "raw" / f"{row.id}.jpg"
        fetch(row.source, path, row.original)
        save(path.with_suffix(".json"), source["photo"])
        save(cache / "meta" / f"s{row.sequence}.json", source["sequence"])
    with TemporaryDirectory(dir=destination.parent) as tmp:
        out = Path(tmp) / "corpus"
        report = ingest(cache, DATA / "manifest.json", out)
        require(report["ledger_sha256"] == corpus.audit["ledger_sha256"], "rendered corpus changed")
        out.rename(destination)
        return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    print(rebuild(args.cache, args.destination))
