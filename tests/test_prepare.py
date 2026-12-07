import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from experiments.ma00a.prepare import write_kits

class KitTest(unittest.TestCase):
    def test_isolated_kits(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "kits"
            base = {"AUTHORING_TASK.md": b"same prompt", "sources/test.csv": b"source"}
            write_kits(out, base, b"schema")
            with ZipFile(out / "MA00A-A-INPUT.zip") as a, ZipFile(out / "MA00A-B-INPUT.zip") as b, ZipFile(out / "MA00A-C-INPUT.zip") as c:
                self.assertEqual(set(a.namelist()), set(base))
                self.assertEqual(set(b.namelist()), set(base) | {"discovery.json"})
                self.assertEqual(set(b.namelist()), set(c.namelist()))
                for name in a.namelist():
                    self.assertEqual(a.read(name), b.read(name))
                for name in b.namelist():
                    self.assertEqual(b.read(name), c.read(name))
            manifest = json.loads((out / "OPERATOR-manifest.json").read_text())
            self.assertEqual(set(manifest["arms"]), {"A", "B", "C"})
