import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from experiments.ma00a.pilot02.prepare import write_kits

class Pilot02KitTest(unittest.TestCase):
    def test_isolation_and_byte_identity(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "kits"
            base = {"AUTHORING_TASK.md": b"task", "sources/test.csv": b"data"}
            write_kits(out, base, b"discovery")
            a, b, c = [out / f"MA00A-P02-{arm}-INPUT.zip" for arm in "ABC"]
            self.assertEqual(b.read_bytes(), c.read_bytes())
            with ZipFile(a) as za, ZipFile(b) as zb:
                self.assertEqual(set(za.namelist()), set(base))
                self.assertEqual(set(zb.namelist()), set(base) | {"discovery.json"})
                for key in base:
                    self.assertEqual(za.read(key), zb.read(key))
