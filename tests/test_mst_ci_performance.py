"""Regression tests for CI measurement and optional lane advice."""
from dataclasses import replace
import unittest

from scripts.mst_ci_performance import (
    Job, Receipt, RunCost, lane_advice, measure, replay_cost, throughput,
)


class PerformanceTests(unittest.TestCase):
    def test_queue_and_execution_are_separate(self):
        a = measure((Job("a", 0, 10, 20), Job("b", 0, 3, 12)), 0)
        self.assertEqual(a["wall_seconds"], 20)
        self.assertEqual(a["queue_job_seconds"], 13)
        self.assertEqual(a["runner_seconds"], 19)

    def test_critical_chain_uses_latest_dependency(self):
        jobs = (Job("a", 0, 2, 10), Job("b", 0, 1, 15),
                Job("c", 17, 20, 25, ("a", "b")))
        x = measure(jobs, 0)
        self.assertEqual(x["critical_chain"], ("b", "c"))
        self.assertEqual(x["critical_dispatch_seconds"], 2)
        self.assertEqual(x["critical_queue_seconds"], 4)
        self.assertEqual(x["critical_execution_seconds"], 19)
        self.assertEqual(x["wall_seconds"], 25)

    def test_invalid_graphs_fail_closed(self):
        for jobs in ((Job("a", 0, 1, 2, ("a",)),),
                     (Job("a", 0, 1, 2, ("missing",)),),
                     (Job("a", 0, 1, 2), Job("a", 0, 1, 2)),
                     (Job("a", 0, 1, 3), Job("b", 2, 3, 4, ("a",)))):
            with self.assertRaises(ValueError):
                measure(jobs, 0)

    def test_invalid_timestamps_and_non_success(self):
        with self.assertRaises(ValueError):
            measure((Job("a", 2, 1, 3),), 0)
        a = measure((Job("a", 0, 1, 3, conclusion="cancelled"),), 0)
        self.assertFalse(a["all_success"])
        self.assertFalse(a["acceptance_authority"])

    def test_replay_cost_is_not_avoidable_cost(self):
        a = RunCost(1, 1, "a"*40, 30, 40, 10, "success")
        b = replace(a, run=2, wall=50, runner=60, conclusion="cancelled")
        r = replay_cost(a, b)
        self.assertTrue(r["same_tree"])
        self.assertEqual(r["replay_runner_seconds"], 60)
        self.assertFalse(r["skip_exact_ci"])
        self.assertFalse(r["avoidable_cost_proven"])

    def test_replay_changed_tree_and_duplicate(self):
        a = RunCost(1, 1, "a"*40, 30, 40, 10, "success")
        self.assertFalse(replay_cost(a, replace(a, run=2, tree="b"*40))["same_tree"])
        with self.assertRaises(ValueError):
            replay_cost(a, a)

    def test_lane_advice_high_and_low(self):
        a = lane_advice(4, 6, (200, 240, 5))
        self.assertEqual(a["optional_future_lanes"], 3)
        self.assertFalse(a["cancel_active"])
        self.assertFalse(a["block_required"])
        self.assertEqual(lane_advice(3, 6, (5, 10, 20))["optional_future_lanes"], 4)

    def test_lane_bounds_hysteresis_and_missing_samples(self):
        for current, limit, samples, expected in (
                (1, 6, (300, 400, 500), 1), (6, 6, (1, 2, 3), 6),
                (3, 6, (60, 90, 120), 3), (3, 6, (500, 500), 3)):
            self.assertEqual(lane_advice(current, limit, samples)["optional_future_lanes"],
                             expected)
        with self.assertRaises(ValueError):
            lane_advice(7, 6, (1, 2, 3))

    def test_throughput_uses_receipt_window_only(self):
        a = (Receipt(1, 10, (508, 509)), Receipt(2, 60, (510,)),
             Receipt(3, 70, (511, 512)))
        r = throughput(a, 0, 60)
        self.assertEqual(r["accepted"], 2)
        self.assertEqual(r["accepted_per_minute"], 2)
        self.assertFalse(r["acceptance_authority"])

    def test_throughput_duplicate_receipts_rejected(self):
        a = Receipt(1, 10, (508, 509))
        for b in (replace(a, checkpoints=(510,)), Receipt(2, 20, (509, 510))):
            with self.assertRaises(ValueError):
                throughput((a, b), 0, 60)

    def test_empty_window_and_invalid_inputs(self):
        self.assertEqual(throughput((), 0, 60)["accepted"], 0)
        with self.assertRaises(ValueError):
            throughput((), 60, 60)
        with self.assertRaises(ValueError):
            lane_advice(3, 5, (float("nan"),))
