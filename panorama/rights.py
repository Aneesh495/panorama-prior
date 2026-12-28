from .records import LICENSE, POLICY, TERMS, capture_domain, require
from .storage import digest, load


def check_rights(root, rows):
    report = load(root / "rights.json")
    require(
        report["schema"] == "prior.rights.v1" and report["policy"] == POLICY,
        "unknown rights record",
    )
    require(report["terms"] == TERMS and report["license"] == LICENSE, "license mismatch")
    require(
        report["permissions"] == ["derive", "train", "redistribute", "ocr"], "permission mismatch"
    )
    manifest = load(root / "manifest.json")
    require(manifest["schema"] == "prior.ingest.v1", "invalid source manifest")
    require(
        len(rows) == len(report["sources"]) == len(manifest["items"]), "incomplete rights records"
    )
    for c, src, ref in zip(rows, report["sources"], manifest["items"], strict=True):
        photo, seq = src["photo"], src["sequence"]
        require(
            ref == {"id": c.id, "split": c.split, "city": c.city, "sha256": c.original},
            "manifest mismatch",
        )
        require(
            photo["id"] == c.id and photo["sequenceId"] == seq["id"] == c.sequence,
            "source id mismatch",
        )
        require(
            photo["status"] == "active"
            and photo["visibility"] == "public"
            and photo["autoImgProcessingResult"] == "BLURRED"
            and photo["orgCode"] == "CMNT",
            "unapproved photo",
        )
        require(
            seq["userId"] == c.contributor and seq["countryCode"] == c.country,
            "missing attribution",
        )
        require(c.domain == capture_domain(seq["uploadSource"]), "domain metadata mismatch")
        require(
            photo["source"] == c.source
            and c.source in (photo["imageLthUrl"], photo["imageProcUrl"]),
            "unregistered variant",
        )
        require(
            c.index == int(photo["sequenceIndex"])
            and c.day == photo["shotDate"][:10]
            and c.projection == photo["projection"],
            "metadata mismatch",
        )
        require(
            c.lat == float(photo["lat"])
            and c.lon == float(photo["lng"])
            and c.heading == float(photo["heading"]) % 360,
            "coordinate mismatch",
        )
    return {
        key: digest(root / key)
        for key in ("rights.json", "manifest.json", "CC-BY-SA-4.0.txt", "borders.json")
    }
