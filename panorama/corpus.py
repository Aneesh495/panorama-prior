from pathlib import Path

from .audit import audit
from .pixels import read
from .records import SPLITS, require
from .rights import check_rights

DATA = Path(__file__).parent / "data"


class Corpus:
    def __init__(self, root=DATA):
        self.path = root
        self.rows, self.audit = audit(root)
        self.audit["sources"] = check_rights(root, self.rows)
        self.by_id = {r.id: r for r in self.rows}
        self.splits = {s: [r for r in self.rows if r.split == s] for s in SPLITS}
        require(all(self.splits.values()), "empty split")

    def pixels(self, key):
        return read(self.path / "pixels" / f"{key}.jpg")
