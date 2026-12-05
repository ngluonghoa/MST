"""Synthetic advisory rolling-window regressions."""
import unittest
from copy import deepcopy
from scripts.mst_ci_rolling_profile import rolling_weights


def profile(run, weights, version="3.11"):
    return {"identity": {"run": str(run), "attempt": "1", "python": version,
                         "sha": "a" * 40, "tree": "b" * 40},
            "module_milliseconds": weights}


class RollingProfileTests(unittest.TestCase):
    def apply(self, profiles, identities=None):
        return rolling_weights("3.11", ["a", "b", "c"], {"b": 30}, profiles,
                               [p["identity"] for p in profiles] if identities is None else identities)

    def test_median_and_fallback(self):
        result = self.apply([profile(1, {"a": 10}), profile(2, {"a": 13}),
                             profile(3, {"a": 999, "old": 500})])
        self.assertEqual(result["module_milliseconds"], {"a": 13, "b": 30, "c": 1000})
        self.assertEqual(result["sample_counts"], {"a": 3, "b": 0, "c": 0})
        self.assertFalse(result["acceptance_authority"])
        self.assertFalse(result["source_authenticity_independently_verified"])
        self.assertFalse(result["runtime_shard_count_changed"])

    def test_even_median_and_empty_window(self):
        self.assertEqual(self.apply([profile(1, {"a": 10}), profile(2, {"a": 11})])
                         ["module_milliseconds"]["a"], 11)
        self.assertEqual(self.apply([])["module_milliseconds"], {"a": 1000, "b": 30, "c": 1000})

    def test_identity_and_version_drift(self):
        p = profile(1, {"a": 10})
        expected = deepcopy(p["identity"])
        expected["tree"] = "c" * 40
        with self.assertRaisesRegex(ValueError, "PROFILE_IDENTITY"):
            self.apply([p], [expected])
        with self.assertRaisesRegex(ValueError, "INVALID_IDENTITY"):
            self.apply([profile(1, {"a": 10}, "3.12")])
        p["identity"]["sha"] = "not-sha"
        with self.assertRaisesRegex(ValueError, "INVALID_IDENTITY"):
            self.apply([p])

    def test_duplicate_retry_order_and_window(self):
        retry = profile(1, {"a": 11})
        retry["identity"]["attempt"] = "2"
        for samples in ([profile(1, {"a": 10}), retry],
                        [profile(2, {}), profile(1, {})]):
            with self.assertRaisesRegex(ValueError, "RUN_ORDER_OR_DUPLICATE"):
                self.apply(samples)
        with self.assertRaisesRegex(ValueError, "INVALID_WINDOW"):
            self.apply([profile(i, {}) for i in range(1, 7)])

    def test_reject_invalid_weights(self):
        for value in (True, 0, -1, 1.5, "10", float("nan")):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "INVALID_WEIGHTS"):
                self.apply([profile(1, {"a": value})])
