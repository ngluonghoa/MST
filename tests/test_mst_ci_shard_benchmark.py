"""CI benchmark accounting negative tests; zero functional checkpoint credit."""
from copy import deepcopy
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import mst_ci_shard_benchmark as bench


class TestShardBenchmark(unittest.TestCase):
    def setUp(self):
        self.groups = {"a": ["a.1", "a.2"], "b": ["b.1"], "c": ["c.1"], "d": ["d.1"]}
        self.bins, _ = bench.plan(self.groups, {"a": 100, "b": 80, "c": 30, "d": 20})
        ids = [i for group in self.groups.values() for i in group]
        self.identity = {"sha": "sha", "tree": "tree", "run": "1", "attempt": "1", "python": "3.11"}
        self.serial = {"identity": self.identity, "part": "serial", "groups": self.groups,
                       "bins": self.bins, "inventory": ids, "selected": ids,
                       "plan_sha256": bench.digest([self.groups, self.bins]),
                       "outcomes": {i: ["PASS", ""] for i in ids}}
        self.shards = {}
        for p, modules in self.bins.items():
            selected = [i for m in modules for i in self.groups[m]]
            self.shards[p] = {**deepcopy(self.serial), "part": p, "selected": selected,
                              "outcomes": {i: ["PASS", ""] for i in selected}}

    def test_balanced_plan_keeps_modules_and_is_deterministic(self):
        self.assertEqual(bench.plan(self.groups, {})[0], bench.plan(dict(reversed(list(self.groups.items()))), {})[0])
        self.assertEqual(set(m for v in self.bins.values() for m in v), set(self.groups))
        self.assertEqual(bench.validate(self.serial, self.shards, self.identity), 5)

    def test_missing_shard_and_wrong_identity_fail_closed(self):
        broken = deepcopy(self.shards)
        del broken["0"]
        with self.assertRaisesRegex(ValueError, "MISSING_SHARD"):
            bench.validate(self.serial, broken, self.identity)
        broken = deepcopy(self.shards)
        broken["0"]["identity"]["sha"] = "other"
        with self.assertRaisesRegex(ValueError, "SHARD_IDENTITY"):
            bench.validate(self.serial, broken, self.identity)

    def test_duplicate_and_missing_outcomes_fail_closed(self):
        broken = deepcopy(self.shards)
        broken["0"]["selected"].append(broken["0"]["selected"][0])
        with self.assertRaisesRegex(ValueError, "SHARD_INVENTORY"):
            bench.validate(self.serial, broken, self.identity)
        broken = deepcopy(self.shards)
        broken["0"]["outcomes"].clear()
        with self.assertRaisesRegex(ValueError, "SHARD_INVENTORY"):
            bench.validate(self.serial, broken, self.identity)

    def test_changed_outcome_and_plan_fail_closed(self):
        broken = deepcopy(self.shards)
        first = broken["0"]["selected"][0]
        broken["0"]["outcomes"][first] = ["SKIP", "not equivalent"]
        with self.assertRaisesRegex(ValueError, "REGRESSION_OUTCOME_DRIFT"):
            bench.validate(self.serial, broken, self.identity)
        broken = deepcopy(self.shards)
        broken["0"]["plan_sha256"] = "forged"
        with self.assertRaisesRegex(ValueError, "SHARD_PLAN_DRIFT"):
            bench.validate(self.serial, broken, self.identity)

    def test_coverage_signature_binds_executed_branches(self):
        report = {"meta": {"version": "7.10.7", "branch_coverage": True},
                  "files": {"a.py": {"executed_branches": [[1, 2]]}}, "totals": {}}
        changed = deepcopy(report)
        changed["files"]["a.py"]["executed_branches"] = [[1, 3]]
        self.assertNotEqual(bench.coverage_signature(report), bench.coverage_signature(changed))
        changed["meta"]["branch_coverage"] = False
        with self.assertRaisesRegex(ValueError, "COVERAGE_IDENTITY"):
            bench.coverage_signature(changed)

    def test_discovery_occurrences_preserve_repeated_raw_test_ids(self):
        class Example(unittest.TestCase):
            def test_same(self):
                pass
        one, two = Example("test_same"), Example("test_same")
        inventory, groups = bench.enumerate_occurrences([one, two])
        keys = list(inventory)
        self.assertEqual(keys, [one.id() + "#1", one.id() + "#2"])
        self.assertEqual(list(groups.values()), [keys])
        expected = list(inventory.items())
        result = unittest.TextTestRunner(
            stream=io.StringIO(),
            resultclass=lambda *args: bench.RecordedResult(*args, expected=expected),
        ).run(unittest.TestSuite([one, two]))
        self.assertTrue(result.wasSuccessful())
        self.assertEqual(result.testsRun, 2)
        self.assertEqual(result.outcomes, {key: ["PASS", ""] for key in keys})

    def test_pr_merge_checkout_binds_ordered_event_parents(self):
        base, head, merge, tree = ("a" * 40, "b" * 40, "c" * 40, "d" * 40)
        with TemporaryDirectory() as directory:
            event = Path(directory) / "event.json"
            event.write_text(json.dumps({"pull_request": {
                "head": {"sha": head}, "base": {"sha": base}}}))
            env = {"GITHUB_REPOSITORY": "ngluonghoa/MST", "GITHUB_SHA": merge,
                   "GITHUB_EVENT_NAME": "pull_request", "GITHUB_EVENT_PATH": str(event),
                   "GITHUB_RUN_ID": "1", "GITHUB_RUN_ATTEMPT": "2"}
            def raw(parents):
                return "tree " + tree + "\n" + "".join("parent " + p + "\n" for p in parents) + "\nmessage"
            with patch.dict(os.environ, env, clear=True):
                with patch.object(bench.subprocess, "check_output", side_effect=[merge, tree, raw([base, head])]):
                    value = bench.identity()
                    self.assertEqual((value["pr_base"], value["pr_head"], value["sha"], value["tree"]),
                                     (base, head, merge, tree))
                for parents in ([head, base], [base], [base, head, "e" * 40], [base, "e" * 40]):
                    with self.subTest(parents=parents):
                        with patch.object(bench.subprocess, "check_output", side_effect=[merge, tree, raw(parents)]):
                            with self.assertRaisesRegex(ValueError, "PR_MERGE_PARENT_IDENTITY"):
                                bench.identity()
                with patch.object(bench.subprocess, "check_output", return_value=head):
                    with self.assertRaisesRegex(ValueError, "CHECKOUT_SHA_MISMATCH"):
                        bench.identity()


class TestAdaptiveTimingPlan(unittest.TestCase):
    def test_version_profile_and_legacy_fallback(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "timings.json"
            path.write_text(json.dumps({"module_milliseconds": {"a": 10},
                                        "module_milliseconds_by_python": {
                                            "3.11": {"a": 20}, "3.12": {"a": 30}}}))
            self.assertEqual(bench.weights_for("3.11", path), {"a": 20})
            self.assertEqual(bench.weights_for("3.12", path), {"a": 30})
            self.assertEqual(bench.weights_for("unknown", path), {"a": 10})

    def test_invalid_weight_types_fail_closed(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "timings.json"
            for bad in (True, 0, -1, 1.5, "12", None):
                path.write_text(json.dumps({"module_milliseconds": {"a": bad}}))
                with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "INVALID_TIMING_WEIGHTS"):
                    bench.weights_for("3.11", path)

    def test_adaptive_planning_preserves_full_module_partition(self):
        groups = {str(i): [f"{i}.test"] for i in range(12)}
        weights = {str(i): (i + 1) * 1000 for i in range(12)}
        for n in (4, 6, 8):
            parts = tuple(str(i) for i in range(n))
            bins, loads = bench.plan(groups, weights, parts)
            self.assertEqual(tuple(bins), parts)
            self.assertEqual(sorted(m for v in bins.values() for m in v), sorted(groups))
            self.assertEqual(sum(loads), sum(weights.values()))
            self.assertEqual(bench.plan(dict(reversed(list(groups.items()))), weights, parts),
                             (bins, loads))
        with self.assertRaisesRegex(ValueError, "INVALID_PLANNING_PARTS"):
            bench.plan(groups, weights, ("0", "1"))
