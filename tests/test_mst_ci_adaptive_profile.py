"""Advisory profiling rejects incomplete or mismatched timing evidence."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts import mst_ci_adaptive_profile as profiler
from scripts import mst_ci_shard_benchmark as bench


class AdaptiveProfileTests(unittest.TestCase):
    def setUp(self):
        self.groups = {str(i): [f"test{i}#1", f"test{i}#2"] for i in range(8)}
        self.inventory = [key for keys in self.groups.values() for key in keys]
        self.identity = {"run": "101", "attempt": "1", "python": "3.11",
                         "sha": "source-sha", "tree": "source-tree"}
        self.weights = {str(i): i + 1 for i in range(8)}
        bins, _ = bench.plan(self.groups, self.weights)
        self.receipts = {}
        for part, modules in bins.items():
            selected = [key for key in self.inventory
                        if any(key in self.groups[module] for module in modules)]
            self.receipts[part] = {
                "identity": self.identity, "part": part, "inventory": self.inventory,
                "groups": self.groups, "bins": bins, "plan_sha256": bench.digest([self.groups, bins]),
                "selected": selected, "outcomes": {key: ["PASS", ""] for key in selected},
                "test_seconds": {key: (i + 1) / 10 for i, key in enumerate(selected)},
                "elapsed_seconds": 100.0,
            }

    def profile(self, receipts=None):
        return profiler.profile(self.receipts if receipts is None else receipts, self.identity,
                                self.inventory, self.groups, self.weights)

    def test_exact_occurrences_and_advisory_plans(self):
        result = self.profile()
        self.assertEqual(result["test_count"], 16)
        self.assertEqual(result["module_count"], 8)
        self.assertFalse(result["acceptance_authority"])
        self.assertFalse(result["source_authenticity_independently_verified"])
        self.assertFalse(result["runtime_shard_count_changed"])
        for size, projection in result["projections"].items():
            self.assertEqual(len(projection["bins"]), int(size))
            self.assertEqual(sorted(m for v in projection["bins"].values() for m in v),
                             sorted(self.groups))
            self.assertEqual(sum(projection["loads_ms"]), sum(result["module_milliseconds"].values()))

    def test_missing_extra_and_invalid_timings_rejected(self):
        for mutation in ("missing", "extra", "bool", "negative", "nan", "infinite", "text"):
            broken = deepcopy(self.receipts)
            times = broken["0"]["test_seconds"]
            key = next(iter(times))
            if mutation == "missing":
                del times[key]
            elif mutation == "extra":
                times["foreign"] = 1
            else:
                times[key] = {"bool": True, "negative": -1, "nan": float("nan"),
                              "infinite": float("inf"), "text": "1"}[mutation]
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                self.profile(broken)

    def test_wrong_attempt_missing_shard_and_overrun_rejected(self):
        broken = deepcopy(self.receipts)
        broken["0"]["identity"]["attempt"] = "2"
        with self.assertRaisesRegex(ValueError, "SHARD_IDENTITY"):
            self.profile(broken)
        broken = deepcopy(self.receipts)
        del broken["0"]
        with self.assertRaisesRegex(ValueError, "SHARD_SET"):
            self.profile(broken)
        broken = deepcopy(self.receipts)
        broken["0"]["elapsed_seconds"] = 0
        with self.assertRaisesRegex(ValueError, "TIMING_EXCEEDS_SHARD"):
            self.profile(broken)

    def test_sealed_artifact_hash_and_exact_folders(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for part, receipt in self.receipts.items():
                folder = root / f"mst-shadow-101-1-3.11-{part}"
                folder.mkdir()
                data = b"synthetic coverage payload"
                (folder / ".coverage").write_bytes(data)
                (folder / "receipt.json").write_text(json.dumps(
                    dict(receipt, coverage_sha256=hashlib.sha256(data).hexdigest())))
            result = profiler.read_profile(root, self.identity, self.inventory,
                                           self.groups, self.weights)
            self.assertEqual(result["test_count"], 16)
            (root / "mst-shadow-101-1-3.11-0" / ".coverage").write_bytes(b"tampered")
            with self.assertRaisesRegex(ValueError, "COVERAGE_HASH"):
                profiler.read_profile(root, self.identity, self.inventory,
                                      self.groups, self.weights)
