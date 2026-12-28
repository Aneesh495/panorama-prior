import json
import os
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile

from .records import ContractError, require


def hash_bytes(data):
    return sha256(data).hexdigest()


def digest(path):
    with path.open("rb") as fd:
        return __import__("hashlib").file_digest(fd, "sha256").hexdigest()


def canonical(obj):
    return (json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def parse(raw):
    def reject(value):
        raise ContractError(f"invalid JSON number {value}")

    return json.loads(raw, object_pairs_hook=unique, parse_constant=reject)


def load(path, max_bytes=16_000_000):
    with path.open("rb") as fd:
        raw = fd.read(max_bytes + 1)
    require(len(raw) <= max_bytes, "JSON size limit exceeded")
    return parse(raw)


@contextmanager
def atomic(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as fd:
        temp = Path(fd.name)
        try:
            yield fd
            fd.flush()
            os.fsync(fd.fileno())
            fd.close()
            os.replace(temp, path)
        finally:
            temp.unlink(missing_ok=True)


def save(path, obj):
    with atomic(path) as fd:
        fd.write(canonical(obj))
