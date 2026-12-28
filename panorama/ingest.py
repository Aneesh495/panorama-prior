"""Convert staged KartaView photos. Never fetch or follow a path from a dataset."""

import re
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory

from .audit import audit
from .pixels import encode, read, street
from .project import view
from .records import SCHEMA, Capture, require
from .storage import digest, hash_bytes, load, save


def make_capture(raw, metadata, sequence, city, split, path):
    require(
        metadata["id"] == path.stem and sequence["id"] == metadata["sequenceId"], "source mismatch"
    )
    require(
        metadata["autoImgProcessingResult"] == "BLURRED"
        and metadata["visibility"] == "public"
        and metadata["status"] == "active"
        and metadata["orgCode"] == "CMNT",
        "unapproved capture",
    )
    require(
        metadata["source"] in (metadata["imageLthUrl"], metadata["imageProcUrl"]),
        "wrong source variant",
    )
    upload = sequence["uploadSource"]
    domain = "Android" if upload == "Android" else "iOS" if upload.startswith("iPhone") else "other"
    image = read(path)
    views = (
        [view(image, angle) for angle in (0, 135)]
        if metadata["projection"] == "SPHERE"
        else [street(image)]
    )
    hashes = []
    for rendered in views:
        data = encode(rendered)
        key = hash_bytes(data)
        (raw / "pixels" / f"{key}.jpg").write_bytes(data)
        hashes.append(key)
    return Capture(
        metadata["id"],
        sequence["id"],
        int(metadata["sequenceIndex"]),
        sequence["userId"],
        city,
        sequence["countryCode"],
        metadata["shotDate"][:10],
        float(metadata["lat"]),
        float(metadata["lng"]),
        float(metadata["heading"]) % 360,
        domain,
        metadata["projection"],
        digest(path),
        metadata["source"],
        split,
        hashes,
    ).validate()


def ingest(source: Path, manifest: Path, dest: Path):
    spec = load(manifest)
    require(
        set(spec) == {"schema", "items"} and spec["schema"] == "prior.ingest.v1",
        "wrong import version",
    )
    require(
        1 <= len(spec["items"]) <= 1200 and not dest.exists(), "invalid size or destination exists"
    )
    ids = set()
    jobs = []
    for item in spec["items"]:
        require(set(item) == {"id", "split", "city", "sha256"}, "invalid import row")
        ident = item["id"]
        require(
            re.fullmatch("[0-9]{1,18}", ident) and ident not in ids, "duplicate or invalid item"
        )
        ids.add(ident)
        path = source / "raw" / f"{ident}.jpg"
        require(
            path.stat().st_size <= 20_000_000 and digest(path) == item["sha256"],
            "source bytes changed",
        )
        m = load(path.with_suffix(".json"))
        seq = m["sequenceId"]
        require(re.fullmatch("[0-9]{1,18}", seq), "invalid sequence")
        s = load(source / "meta" / f"s{seq}.json")
        jobs.append((m, s, item["city"], item["split"], path))
    require(sum(p.stat().st_size for *_, p in jobs) <= 1_000_000_000, "source storage limit")
    with TemporaryDirectory(dir=dest.parent) as tmp:
        out = Path(tmp) / "corpus"
        (out / "pixels").mkdir(parents=True)
        rows = [asdict(make_capture(out, *args)) for args in jobs]
        save(out / "ledger.json", {"schema": SCHEMA, "captures": rows})
        _, report = audit(out)
        out.rename(dest)
        return report
