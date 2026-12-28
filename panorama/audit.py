from io import BytesIO
from itertools import combinations
from pathlib import Path

import numpy as np
from PIL import Image

from .pixels import SIZE
from .records import SCHEMA, Capture, require
from .storage import digest, load


def difference_hash(image):
    small = np.asarray(image.convert("L").resize((9, 8), Image.Resampling.LANCZOS))
    return int.from_bytes(np.packbits(small[:, 1:] > small[:, :-1]).tobytes(), "big")


def check_pixels(path, expected):
    require(
        path.is_file() and not path.is_symlink() and path.stat().st_size <= 1_000_000,
        "missing or unsafe raster",
    )
    raw = path.read_bytes()
    from .storage import hash_bytes

    require(hash_bytes(raw) == expected, "raster digest mismatch")
    with Image.open(BytesIO(raw), formats=("JPEG",)) as im:
        require(im.size == SIZE and im.mode == "RGB", "unexpected pixel geometry")
        require(
            not im.getexif()
            and not im.info.keys() - {"jfif", "jfif_version", "jfif_unit", "jfif_density"},
            "metadata in pixels",
        )
        require(all(tag == "APP0" for tag, _ in im.applist), "embedded application payload")
        require(raw.endswith(b"\xff\xd9") and raw.count(b"\xff\xd9") == 1, "trailing JPEG payload")
        return difference_hash(im)


def check_groups(rows):
    seen = {}
    unique = set()
    for c in rows:
        for key in ("id", "original", "frame", "pixels"):
            values = {
                "id": [c.id],
                "original": [c.original],
                "frame": [(c.sequence, c.index)],
                "pixels": c.pixels,
            }[key]
            for val in values:
                require((key, val) not in unique, f"duplicate {key} {val}")
                unique.add((key, val))
        for key in ("city", "region", "contributor", "day", "sequence"):
            value = getattr(c, key)
            require(
                seen.setdefault((key, value), c.split) == c.split, f"{key} crosses splits: {value}"
            )
    nearest = float("inf")
    for a, b in combinations(rows, 2):
        if a.split != b.split:
            nearest = min(nearest, a.point.distance(b.point))
    require(nearest >= 25, "cross-split neighbors closer than 25 km")
    return nearest


def audit(root: Path):
    data = load(root / "ledger.json")
    require(set(data) == {"schema", "captures"} and data["schema"] == SCHEMA, "unsupported corpus")
    require(1 <= len(data["captures"]) <= 1200, "corpus size outside bounds")
    rows = [Capture.parse(row) for row in data["captures"]]
    nearest = check_groups(rows)
    fingerprints = {}
    for row in rows:
        for key in row.pixels:
            fingerprints[key] = check_pixels(root / "pixels" / f"{key}.jpg", key)
    require(
        {p.name for p in (root / "pixels").iterdir()} == {f"{k}.jpg" for k in fingerprints},
        "unregistered pixel file",
    )
    closest = 64
    for a, b in combinations(rows, 2):
        if a.split == b.split:
            continue
        for left in a.pixels:
            for right in b.pixels:
                diff = (fingerprints[left] ^ fingerprints[right]).bit_count()
                require(diff > 5, f"near duplicate: {a.id} {b.id}")
                closest = min(closest, diff)
    return rows, {
        "captures": len(rows),
        "views": len(fingerprints),
        "min_cross_split_km": nearest,
        "min_cross_split_dhash": closest,
        "ledger_sha256": digest(root / "ledger.json"),
    }
