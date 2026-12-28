"""Tesseract is optional at inference. Raw text stays in memory."""

import csv
import hashlib
import io
import subprocess
import unicodedata

import numpy as np

from .pixels import encode
from .records import require
from .storage import digest, save

WIDTH = 36
ENGINE = "tesseract 5.5.3"
ENG = "7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2"


def summarize(tsv):
    result = np.zeros(WIDTH)
    for row in csv.DictReader(io.StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE):
        if row.get("level") != "5" or not row.get("text"):
            continue
        weight = max(0, min(1, float(row["conf"]) / 100))
        if weight < 0.35:
            continue
        word = unicodedata.normalize("NFKC", row["text"]).casefold()
        chars = "".join(c for c in word if c.isalnum())
        if len(chars) < 2:
            continue
        result[0] += weight
        result[1] += weight * sum(c.isnumeric() for c in chars) / len(chars)
        result[2] += weight * sum(not c.isascii() for c in chars) / len(chars)
        result[3] += weight * min(1, len(chars) / 10)
        for i in range(len(chars) - 1):
            digest = hashlib.blake2s(chars[i : i + 2].encode(), digest_size=2).digest()
            result[4 + digest[0] % 32] += weight * (1 if digest[1] % 2 else -1)
    return np.tanh(result / 3)


def recognize(im):
    proc = subprocess.run(
        ["tesseract", "stdin", "stdout", "-l", "eng", "--psm", "11", "tsv"],
        input=encode(im),
        capture_output=True,
        timeout=8,
        check=True,
    )
    return summarize(proc.stdout.decode("utf8"))


def build(corpus, language, out):
    require(digest(language) == ENG, "OCR language data mismatch")
    version = (
        subprocess.check_output(["tesseract", "--version"], timeout=5).decode().splitlines()[0]
    )
    require(version == ENGINE, "unexpected Tesseract version")
    features = {
        key: recognize(corpus.pixels(key)).tolist() for r in corpus.rows for key in r.pixels
    }
    save(
        out,
        {
            "version": ENGINE,
            "language": ENG,
            "features": features,
            "ledger": corpus.audit["ledger_sha256"],
        },
    )
