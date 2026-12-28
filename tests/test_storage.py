import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from panorama.records import ContractError
from panorama.storage import atomic, load, parse, save


class Storage(unittest.TestCase):
    def test_duplicate(self):
        for bad in ['{"a":1,"a":1}', '{"x":NaN}']:
            with self.assertRaises(ContractError):
                parse(bad)

    def test_restart(self):
        with TemporaryDirectory() as root:
            p = Path(root) / "file.json"
            save(p, {"ok": True})
            with self.assertRaises(OSError), atomic(p) as fd:
                fd.write(b"interrupted")
                raise OSError("disk full")
            self.assertEqual(load(p), {"ok": True})
            self.assertEqual(list(p.parent.iterdir()), [p])
