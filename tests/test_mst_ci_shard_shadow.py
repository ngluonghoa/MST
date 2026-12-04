"""Shadow partition verifier: independent discovery and same-attempt evidence."""
import copy
import unittest
from scripts import mst_ci_shard_benchmark as bench
from scripts.mst_ci_shard_shadow import validate


class ShadowTests(unittest.TestCase):
    def setUp(self):
        self.inventory = ["a#1", "a#2", "b#1", "c#1", "d#1"]
        self.groups = {"a": self.inventory[:2], "b": ["b#1"], "c": ["c#1"], "d": ["d#1"]}
        self.weights = {}
        self.identity = {"sha": "a", "tree": "b", "run": "1", "attempt": "2", "python": "3.12"}
        bins, _ = bench.plan(self.groups, self.weights)
        self.shards = {}
        for part in bench.PARTS:
            keys = {k for m in bins[part] for k in self.groups[m]}
            self.shards[part] = dict(identity=self.identity, part=part, inventory=self.inventory,
                groups=self.groups, bins=bins, plan_sha256=bench.digest([self.groups, bins]),
                selected=[k for k in self.inventory if k in keys], outcomes={k: ["PASS", ""] for k in keys})

    def check(self, shards):
        return validate(self.inventory, self.groups, self.weights, shards, self.identity)

    def test_exact_inventory_including_repeated_raw_ids(self):
        self.assertEqual(set(self.check(self.shards)), set(self.inventory))

    def test_missing_shard_and_mixed_attempt(self):
        altered = copy.deepcopy(self.shards)
        del altered["0"]
        with self.assertRaisesRegex(ValueError, "SHARD_SET"):
            self.check(altered)
        altered = copy.deepcopy(self.shards)
        altered["0"]["identity"] = dict(self.identity, attempt="1")
        with self.assertRaisesRegex(ValueError, "SHARD_IDENTITY"):
            self.check(altered)

    def test_forged_discovery_and_partition(self):
        altered = copy.deepcopy(self.shards)
        altered["0"]["inventory"] = self.inventory[:-1]
        with self.assertRaisesRegex(ValueError, "PLAN_DRIFT"):
            self.check(altered)
        altered = copy.deepcopy(self.shards)
        altered["0"]["selected"] = []
        with self.assertRaisesRegex(ValueError, "SHARD_INVENTORY"):
            self.check(altered)

    def test_failed_or_missing_outcome(self):
        altered = copy.deepcopy(self.shards)
        key = altered["0"]["selected"][0]
        altered["0"]["outcomes"][key] = ["FAIL", ""]
        with self.assertRaisesRegex(ValueError, "NON_SUCCESS"):
            self.check(altered)
        del altered["0"]["outcomes"][key]
        with self.assertRaisesRegex(ValueError, "SHARD_INVENTORY"):
            self.check(altered)
