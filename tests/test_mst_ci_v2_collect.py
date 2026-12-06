"""Exact artifact grouping before the independent lane verifier."""
from pathlib import Path
import tempfile
import unittest
from scripts.mst_ci_v2_collect import collect


class CollectTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "input"
        self.root.mkdir()
        self.dest = self.root.parent / "output"
        self.ident = {"python": "3.11", "run": "123", "attempt": "2"}
        self.parts = [self.root / f"mst-v2-shadow-123-2-3.11-{i}" for i in range(4)]
        for i, part in enumerate(self.parts):
            part.mkdir()
            (part / "outer.json").write_bytes(str(i).encode())

    def test_exact_names_and_bytes(self):
        collect(self.root, self.dest, self.ident, "3.11")
        self.assertEqual({p.name for p in self.dest.iterdir()}, {"0", "1", "2", "3"})
        for i in range(4):
            self.assertEqual((self.dest / str(i) / "outer.json").read_bytes(), str(i).encode())

    def test_wrong_attempt_or_python_rejected(self):
        for ident, version in (({**self.ident, "attempt": "3"}, "3.11"),
                               (self.ident, "3.12"), ({**self.ident, "run": "../123"}, "3.11")):
            with self.subTest(ident=ident, version=version), self.assertRaises(ValueError):
                collect(self.root, self.dest, ident, version)
        self.assertFalse(self.dest.exists())

    def test_extra_and_missing_rejected(self):
        extra = self.root / "unexpected"
        extra.mkdir()
        with self.assertRaisesRegex(ValueError, "V2_COLLECT_SET"):
            collect(self.root, self.dest, self.ident, "3.11")
        extra.rmdir()
        (self.parts[0] / "outer.json").unlink()
        self.parts[0].rmdir()
        with self.assertRaisesRegex(ValueError, "V2_COLLECT_SET"):
            collect(self.root, self.dest, self.ident, "3.11")

    def test_symlink_and_existing_destination_rejected(self):
        self.dest.mkdir()
        with self.assertRaisesRegex(ValueError, "V2_COLLECT_DEST"):
            collect(self.root, self.dest, self.ident, "3.11")
        self.dest.rmdir()
        target = self.root.parent / "outside"
        self.parts[0].rename(target)
        self.parts[0].symlink_to(target, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "V2_COLLECT_FOLDER"):
            collect(self.root, self.dest, self.ident, "3.11")
        self.assertFalse(self.dest.exists())
