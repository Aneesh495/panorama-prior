from pathlib import Path

from .audit import audit
from .pixels import read
from .raster import image, restore
from .records import SPLITS, require
from .rights import check_rights
from .storage import digest

DATA = Path(__file__).parent / "data"


class Corpus:
    def __init__(self, root=DATA):
        self.path = root
        self.rows, self.audit = audit(root)
        self.audit["sources"] = check_rights(root, self.rows)
        self.views = restore(root, self.rows, self.audit["ledger_sha256"])
        self.audit["sources"].update(
            {name: digest(root / name) for name in ("views.json", "views.rgb")}
        )
        self.by_id = {r.id: r for r in self.rows}
        self.splits = {s: [r for r in self.rows if r.split == s] for s in SPLITS}
        require(all(self.splits.values()), "empty split")

    def model_image(self, key):
        return image(self.views[key])

    def pixels(self, key):
        return read(self.path / "pixels" / f"{key}.jpg")
