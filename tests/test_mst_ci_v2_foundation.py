"""Actual SQLite combine tests; no live provider or acceptance authority."""
from pathlib import Path
import tempfile
import unittest

import coverage

from scripts.mst_ci_v2_foundation import combine_verified
from scripts.mst_ci_v2_replay import coverage_arcs


class V2AggregateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.config = self.root / "coverage.ini"
        self.config.write_text("[run]\nbranch = True\nrelative_files = True\n")
        self.destination = self.root / "combined"

    def blob(self, name, context, arcs):
        path = self.root / name
        data = coverage.CoverageData(basename=str(path))
        data.set_context(context)
        data.add_arcs({"src/swing_trading/fake.py": set(arcs)})
        data.write()
        return path.read_bytes()

    def test_exact_context_aware_union(self):
        a = self.blob("a", "one", [(1, 2), (2, 3)])
        b = self.blob("b", "two", [(1, 2), (2, 4)])
        expected = coverage_arcs(a) | coverage_arcs(b)
        combine_verified((a, b), expected, self.destination, config_file=self.config)
        self.assertEqual(coverage_arcs(self.destination.read_bytes()), expected)
        self.assertEqual(len(expected), 4)

    def test_wrong_expected_union_fails(self):
        a = self.blob("a", "one", [(1, 2)])
        with self.assertRaisesRegex(ValueError, "V2_COMBINED_ARC_DRIFT"):
            combine_verified((a,), set(), self.destination, config_file=self.config)

    def test_existing_destination_and_invalid_bytes_fail(self):
        a = self.blob("a", "one", [(1, 2)])
        self.destination.write_bytes(b"untouched")
        with self.assertRaisesRegex(ValueError, "V2_AGGREGATE_DEST"):
            combine_verified((a,), coverage_arcs(a), self.destination, config_file=self.config)
        self.assertEqual(self.destination.read_bytes(), b"untouched")
        with self.assertRaisesRegex(ValueError, "V2_AGGREGATE_BYTES"):
            combine_verified((), set(), self.root / "new", config_file=self.config)
