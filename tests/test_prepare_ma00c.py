import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from unittest.mock import patch
from experiments.ma00c.pilot01 import prepare

class ConflictingKitTest(unittest.TestCase):
    def test_pinned_source_allowlist_and_arm_identity(self):
        calls = []
        def fake_git(repo, ref, path):
            calls.append((ref, path))
            return path.encode()
        with patch.object(prepare, "git_file", side_effect=fake_git), patch.object(
            prepare.subprocess, "check_output", return_value=prepare.CORE + "\n"
        ):
            base = prepare.build_payload(Path("core"), Path("custody"))
        self.assertEqual(len([p for ref, p in calls if ref == prepare.CUSTODY]), 7)
        self.assertEqual({p for ref, p in calls if ref == prepare.CUSTODY},
                         {prepare.PREFIX + n for n in prepare.SOURCES})
        self.assertFalse(any("operator/" in p or "oracle/" in p for _, p in calls))
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "kits"
            prepare.write_kits(out, base, b"discovery")
            a, b, c = [out / f"MA00C-P01-{arm}-INPUT.zip" for arm in "ABC"]
            self.assertEqual(b.read_bytes(), c.read_bytes())
            with ZipFile(a) as za, ZipFile(b) as zb:
                self.assertEqual(set(zb.namelist()) - set(za.namelist()), {"discovery.json"})
                self.assertEqual(set(za.namelist()), set(base))
                self.assertTrue(all(za.read(n) == zb.read(n) == base[n] for n in base))
                self.assertIsNone(za.testzip())
                self.assertIsNone(zb.testzip())
