"""Exact UTC source is eligible only with intact fixtures; other drift rolls back."""
import unittest
from scripts.mst_ci_v2_mode import choose, PATH, OLD, NEW, SOURCE
from scripts.mst_ci_v2_utc_candidate import UTC_SOURCE


class UTCReviewedModeTests(unittest.TestCase):
    def test_exact_source_and_fixture_only(self):
        pins = {PATH: OLD, "tests/test_other.py": "a"*40}
        tree = {PATH: ("100644", "blob", NEW), "tests/test_other.py": ("100644", "blob", "a"*40)}
        self.assertEqual(choose(UTC_SOURCE, pins, tree)["reason"], "EXACT_UTC_QUALIFIED_CANDIDATE")
        self.assertEqual(choose(SOURCE, pins, tree)["reason"], "EXACT_QUALIFIED_INPUT")
        self.assertEqual(choose("b"*40, pins, tree)["mode"], "rolling")
        self.assertEqual(choose(UTC_SOURCE, pins, {PATH: tree[PATH]})["reason"], "COMMITTED_FIXTURE_EVOLUTION")
        with self.assertRaises(ValueError):
            choose(UTC_SOURCE, pins, {**tree, PATH: ("120000", "blob", NEW)})
