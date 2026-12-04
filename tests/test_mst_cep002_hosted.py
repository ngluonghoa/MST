"""Hosted CLI optimization preserves full verifier and rejects drift."""
import unittest
from scripts.mst_cep002_hosted import BulkCommitRead, full_audit

A, B = "a" * 40, "b" * 40


def row(sha):
    return {"sha": sha, "parents": [], "commit": {"tree": {"sha": A}, "message": "test"}}


class HostedAuditTests(unittest.TestCase):
    def test_bulk_cache_immutable_only(self):
        calls = []
        def get(path):
            calls.append(path)
            if path == "/pulls/1":
                return {"merged": True, "commits": 2, "head": {"sha": B}}
            if path == "/pulls/1/commits?per_page=100":
                return [row(A), row(B)]
            return {"live": len(calls)}
        reader = BulkCommitRead(get)
        reader("/pulls/1")
        reader("/commits/" + A)["commit"]["message"] = "tampered"
        self.assertEqual(reader("/commits/" + A), row(A))
        self.assertEqual(reader.hits, 2)
        self.assertNotEqual(reader("/branches/main"), reader("/branches/main"))

    def test_bulk_bad_head_rejected(self):
        def get(path):
            if path == "/pulls/1":
                return {"merged": True, "commits": 2, "head": {"sha": B}}
            return [row(B), row(A)]
        with self.assertRaisesRegex(ValueError, "HOSTED_COMMIT_HEAD"):
            BulkCommitRead(get)("/pulls/1")

    def test_full_live_no_authority(self):
        def get(path):
            self.assertEqual(path, "/branches/main")
            return {"commit": {"sha": A}}
        result = full_audit(get, 214, lambda g, i: ({"native_activation": {}}, [], {}),
                            lambda g, s, r: {"main_sha": A, "bcg": "PASS"}, lambda x: x)
        self.assertFalse(result["acceptance_authority"])
        self.assertFalse(result["incremental_baseline_authorized"])
        self.assertEqual(result["api_requests"], 2)

    def test_ledger_and_main_drift(self):
        states = iter([({"native_activation": {}}, [], {}), ({"native_activation": {}}, [1], {})])
        with self.assertRaisesRegex(ValueError, "HOSTED_LEDGER_CHANGED"):
            full_audit(lambda p: {"commit": {"sha": A}}, 214, lambda g, i: next(states),
                       lambda g, s, r: {"main_sha": A}, lambda x: x)
        heads = iter([A, B])
        with self.assertRaisesRegex(ValueError, "HOSTED_MAIN_CHANGED"):
            full_audit(lambda p: {"commit": {"sha": next(heads)}}, 214,
                       lambda g, i: ({"native_activation": {}}, [], {}),
                       lambda g, s, r: {"main_sha": A}, lambda x: x)
