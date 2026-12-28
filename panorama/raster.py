"""Stable decoded model inputs for the frozen corpus.

JPEG decoders can produce different chroma interpolation near tile boundaries.
Record the exact model-sized RGB bytes once and bind each row to its source.
"""

from PIL import Image

from .pixels import read
from .records import require
from .storage import atomic, digest, hash_bytes, load, save

SIZE = (96, 64)
STRIDE = SIZE[0] * SIZE[1] * 3
FORMAT = "prior.rgb.v1"


def freeze(corpus_path):
    ledger = corpus_path / "ledger.json"
    keys = [key for row in load(ledger)["captures"] for key in row["pixels"]]
    entries = []
    with atomic(corpus_path / "views.rgb") as out:
        for key in keys:
            source = corpus_path / "pixels" / f"{key}.jpg"
            require(digest(source) == key, "source raster changed")
            rgb = read(source).resize(SIZE, Image.Resampling.BILINEAR).tobytes()
            entries.append({"source": key, "rgb": hash_bytes(rgb)})
            out.write(rgb)
    save(
        corpus_path / "views.json",
        {"schema": FORMAT, "size": list(SIZE), "ledger": digest(ledger), "entries": entries},
    )


def restore(path, rows, ledger):
    header = load(path / "views.json")
    require(
        set(header) == {"schema", "size", "ledger", "entries"} and header["schema"] == FORMAT,
        "bad raster schema",
    )
    require(header["size"] == list(SIZE) and header["ledger"] == ledger, "raster binding mismatch")
    keys = [key for row in rows for key in row.pixels]
    require(
        len(keys) == len(header["entries"])
        and (path / "views.rgb").stat().st_size == STRIDE * len(keys),
        "incomplete raster data",
    )
    views = {}
    with (path / "views.rgb").open("rb") as fd:
        for key, record in zip(keys, header["entries"], strict=True):
            data = fd.read(STRIDE)
            require(record == {"source": key, "rgb": hash_bytes(data)}, "raster changed")
            views[key] = data
    return views


def image(data):
    return Image.frombytes("RGB", SIZE, data)
