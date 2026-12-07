"""Fail-closed regression tests for speculative evidence advice."""
from dataclasses import replace
import unittest

from scripts.mst_ci_speculative import (
    Evidence, PythonProof, Snapshot, REQUIRED_QA, compare,
)


def evidence():
    snap = Snapshot("ngluonghoa/MST", ".github/workflows/ci.yml",
                    "1"*40, "2"*40, "3"*40, "4"*40, "5"*40,
                    "pull_request", 100, 1, "6"*64, "7"*64, "8"*64)
    py = tuple(PythonProof(v, "1"*64, "2"*64, "3"*64, "4"*64, 10, 10)
               for v in ("3.11", "3.12"))
    return Evidence(snap, py, tuple((k, "9"*64) for k in REQUIRED_QA),
                    True, True)


class SpeculativeEvidenceTests(unittest.TestCase):
    def test_same_run_is_diagnostic_only(self):
        a = evidence()
        r = compare(a, a)
        self.assertEqual(r["status"], "SAME_RUN_DIAGNOSTIC")
        self.assertFalse(r["acceptance_authority"])
        self.assertFalse(r["skip_exact_ci"])

    def test_equal_tree_different_base_checkout_is_diagnostic(self):
        a = evidence()
        b = replace(a, snapshot=replace(a.snapshot, checkout="a"*40,
                                       base="b"*40, head="c"*40, run=101))
        r = compare(a, b)
        self.assertEqual(r["status"], "EQUIVALENT_DIAGNOSTIC")
        self.assertEqual(r["changed_identity"], ("checkout", "base", "head", "run"))
        self.assertFalse(r["skip_exact_ci"])

    def test_snapshot_drift_needs_fresh_proof(self):
        a = evidence()
        for field in ("tree", "workflow_blob", "environment", "dependencies", "layout"):
            with self.subTest(field=field):
                v = "a"*len(getattr(a.snapshot, field))
                b = replace(a, snapshot=replace(a.snapshot, run=101, **{field: v}))
                r = compare(a, b)
                self.assertEqual(r["status"], "FRESH_PROOF_REQUIRED")
                self.assertIn(field.upper(), r["reasons"])

    def test_unverified_or_failed_native_cannot_be_reused(self):
        a = evidence()
        for field in ("native_success", "verified_artifacts"):
            self.assertEqual(compare(a, replace(a, **{field: False}))["status"],
                             "UNVERIFIED")

    def test_incomplete_duplicate_or_failed_python_proof(self):
        a = evidence()
        for p in (a.python[:1], (a.python[0], a.python[0]),
                  (replace(a.python[0], passed=9), a.python[1])):
            self.assertEqual(compare(a, replace(a, python=p))["status"], "UNVERIFIED")

    def test_outcome_arc_wheel_inventory_drift(self):
        a = evidence()
        for field in ("inventory", "outcomes", "arcs", "wheel_members"):
            p = (replace(a.python[0], **{field: "a"*64}), a.python[1])
            self.assertEqual(compare(a, replace(a, python=p))["status"],
                             "FRESH_PROOF_REQUIRED")

    def test_missing_duplicate_or_changed_qa(self):
        a = evidence()
        for qa in (a.qa[:-1], (a.qa[0],)*len(a.qa)):
            self.assertEqual(compare(a, replace(a, qa=qa))["status"], "UNVERIFIED")
        b = replace(a, qa=(("bandit", "a"*64),)+a.qa[1:])
        self.assertEqual(compare(a, b)["status"], "FRESH_PROOF_REQUIRED")

    def test_conflicting_run_identity(self):
        a = evidence()
        b = replace(a, snapshot=replace(a.snapshot, base="a"*40))
        self.assertEqual(compare(a, b)["reasons"], ("RUN_IDENTITY_CONFLICT",))

    def test_other_repo_or_invalid_attempt(self):
        a = evidence()
        for change in ({"repo": "ngluonghoa/MFX"}, {"attempt": True}, {"tree": "0"*40}):
            b = replace(a, snapshot=replace(a.snapshot, **change))
            self.assertEqual(compare(a, b)["status"], "UNVERIFIED")

    def test_event_change_requires_equal_context_and_never_accepts(self):
        a = evidence()
        b = replace(a, snapshot=replace(a.snapshot, event="push", run=101))
        self.assertFalse(compare(a, b)["acceptance_authority"])
        b = replace(b, snapshot=replace(b.snapshot, environment="a"*64))
        self.assertEqual(compare(a, b)["status"], "FRESH_PROOF_REQUIRED")
