"""Pinned MST scheduling integration; no functional checkpoint credit."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import mst_ci_shard_benchmark as bench


class PinnedScheduleIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.groups = {m: [m + "#1"] for m in (
            "test_synthetic_benchmark_detail1128",
            "test_synthetic_benchmark_archive1117",
            "test_synthetic_source_archive1139",
            "test_synthetic_ablation_archive1149", "new_module")}
        self.inventory = [k for ids in self.groups.values() for k in ids]
        self.identity = {"sha": "a"*40, "tree": "b"*40, "run": "1",
                         "attempt": "1", "python": "3.11"}

    def schedule(self, **kwargs):
        return bench.scheduling_plan(self.inventory, self.groups, self.identity, **kwargs)

    def test_pinned_profile_and_version_specific_weights(self):
        profile = json.loads(bench.ROLLING_PROFILE.read_text())
        self.assertEqual(bench.digest(profile), bench.ROLLING_DIGEST)
        schedule = self.schedule()
        self.assertEqual(schedule["mode"], "rolling")
        self.assertEqual(schedule["profile_sha256"], bench.ROLLING_DIGEST)
        heavy = "test_synthetic_benchmark_detail1128"
        self.assertEqual(schedule["weights"][heavy], 298988)
        self.assertEqual(schedule["weight_sources"]["test_synthetic_source_archive1139"], "rolling")
        self.assertEqual(schedule["weight_sources"]["test_synthetic_ablation_archive1149"], "default")
        self.assertEqual(schedule["weight_sources"]["new_module"], "default")
        self.identity["python"] = "3.12"
        self.assertEqual(self.schedule()["weights"][heavy], 282377)
        self.assertFalse(schedule["acceptance_authority"])

    def test_missing_corrupt_and_explicit_static_control(self):
        expected = self.schedule(static_control=True)
        self.assertEqual(expected["mode"], "static")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "profile.json"
            with patch.object(bench, "ROLLING_PROFILE", path):
                for corrupt in (False, True):
                    if corrupt:
                        path.write_text("{}")
                    current = self.schedule()
                    self.assertEqual(current["mode"], "static")
                    self.assertEqual(current["bins"], expected["bins"])
                    self.assertEqual(current["weights"], expected["weights"])

    def test_receipt_digest_binds_identity_discovery_weights_and_mode(self):
        schedule = self.schedule()
        receipt = bench.schedule_evidence(schedule)
        self.assertEqual(receipt, bench.schedule_evidence(self.schedule()))
        self.assertNotEqual(receipt, bench.schedule_evidence(self.schedule(static_control=True)))
        for field, value in (("identity", {**self.identity, "attempt": "2"}),
                             ("discovery_sha256", "0"*64),
                             ("weights", {**schedule["weights"], "new_module": 2})):
            tampered = deepcopy(schedule)
            tampered[field] = value
            self.assertNotEqual(bench.schedule_evidence(tampered), receipt)

    def test_static_profile_corruption_fatal_even_with_rolling(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "static.json"
            path.write_text('{"module_milliseconds":{"a":1}}')
            with patch.object(bench, "WEIGHTS", path):
                with self.assertRaisesRegex(ValueError, "STATIC_BASELINE_INVALID"):
                    self.schedule()
