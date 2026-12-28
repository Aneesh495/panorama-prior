import unittest
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from panorama.corpus import DATA, Corpus
from panorama.raster import restore
from panorama.records import ContractError


class Raster(unittest.TestCase):
    def test_tampering(self):
        corpus = Corpus()
        with TemporaryDirectory() as tmp:
            path = Path(tmp)
            for name in ("views.rgb", "views.json"):
                copyfile(DATA / name, path / name)
            raw = path / "views.rgb"
            with raw.open("r+b") as fd:
                byte = fd.read(1)
                fd.seek(0)
                fd.write(bytes([byte[0] ^ 1]))
            with self.assertRaises(ContractError):
                restore(path, corpus.rows, corpus.audit["ledger_sha256"])
