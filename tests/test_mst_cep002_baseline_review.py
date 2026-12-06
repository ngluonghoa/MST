import io
import json
import unittest
import zipfile
from hashlib import sha256

from scripts.mst_cep002_baseline_review import (review_archive, verify_docs, DOCS,
                                               WORKFLOW, BRANCH, WORKFLOW_BLOB,
                                               V2_REFRESH_BRANCH, V2_REFRESH_WORKFLOW_BLOB,
                                               reviewed_incremental_candidate)
from scripts.mst_cep002_incremental import canonical
import test_mst_cep002_incremental as fixture
B, D = fixture.B, fixture.D


class BaselineReviewTests(unittest.TestCase):
    def setUp(self):
        self.case = fixture.IncrementalTests()
        self.case.setUp()
        self.raw, self.pin = self.case.export()
        b = json.loads(self.raw)
        self.evidence = {"checkout": B, "tree": D, "run": "1", "attempt": "1",
                         "verifier": D, "baseline_sha256": self.pin,
                         "commit_count": len(b["commits"]), "workflow_count": len(b["workflows"]),
                         "report": b["report"], "acceptance_authority": False}
        self.docs = {k: {"revision": k + "-readback", "acceptance_sha256": "a"*64} for k in DOCS}
        self.archive = self.zip_bytes()
        self.run = {"id": 1, "run_attempt": 1, "head_sha": B, "head_branch": BRANCH,
                    "path": WORKFLOW, "event": "push", "status": "completed", "conclusion": "success"}
        self.jobs = {"total_count": 3, "jobs": [
            {"id": i, "name": n, "run_id": 1, "run_attempt": 1, "head_sha": B,
             "status": "completed", "conclusion": "success"}
            for i, n in enumerate(("tests (3.11)", "tests (3.12)", "baseline"), 1)]}
        self.artifact = {"id": 2, "name": "mst-cep002-baseline-candidate-1-1",
                         "expired": False, "workflow_run": {"id": 1, "head_sha": B}}

    def zip_bytes(self, extra=False):
        f = io.BytesIO()
        with zipfile.ZipFile(f, "w") as z:
            z.writestr("baseline.json", self.raw)
            z.writestr("evidence.json", canonical(self.evidence))
            if extra:
                z.writestr("extra", b"unexpected")
        return f.getvalue()

    def get(self, path):
        if path == "/actions/runs/1":
            return self.run
        if path == "/commits/" + B:
            return {"sha": B, "commit": {"tree": {"sha": D}}}
        if path == "/contents/" + WORKFLOW + "?ref=" + B:
            return {"sha": WORKFLOW_BLOB}
        if path == f"/commits/{B}/check-runs?filter=all&per_page=100&page=1":
            return {"check_runs": [{**j, "app": {"slug": "github-actions"},
                                     "details_url": f"https://github.com/ngluonghoa/MST/actions/runs/1/job/{j['id']}"}
                                    for j in self.jobs["jobs"]]}
        if path == "/actions/runs/1/jobs?filter=latest&per_page=100":
            return self.jobs
        if path == "/actions/artifacts/2":
            return {**self.artifact, "digest": "sha256:" + sha256(self.archive).hexdigest()}
        raise AssertionError(path)

    def review(self):
        return review_archive(self.get, self.archive, 2, 1, 1, B, D, 214, D,
                              self.docs, "synthetic reconciliation only")

    def test_native_archive_and_no_self_authorization(self):
        raw, reviewed = self.review()
        self.assertEqual(raw, self.raw)
        r = json.loads(reviewed)
        self.assertEqual(r["baseline_sha256"], self.pin)
        self.assertFalse(r["incremental_baseline_authorized"])
        self.assertFalse(r["acceptance_authority"])

    def test_exact_v2_refresh_route_accepts_only_corrected_blob(self):
        self.run["head_branch"] = V2_REFRESH_BRANCH
        original = self.get
        def route(path):
            if path.startswith("/contents/"):
                return {"sha": V2_REFRESH_WORKFLOW_BLOB}
            return original(path)
        self.assertEqual(V2_REFRESH_WORKFLOW_BLOB, "fc6d1fb9af1d801021b32b6f9aec63aceddc6857")
        self.get = route
        self.review()
        def stale_route(path):
            if path.startswith("/contents/"):
                return {"sha": "5e85191cedc51eaaf10f7ff4c23dfb89413b1bff"}
            return original(path)
        self.get = stale_route
        with self.assertRaisesRegex(ValueError, "BASELINE_NATIVE_WORKFLOW"):
            self.review()

    def test_failed_run_wrong_attempt_and_job_rejected(self):
        self.run["conclusion"] = "failure"
        with self.assertRaisesRegex(ValueError, "BASELINE_NATIVE_RUN"):
            self.review()
        self.run["conclusion"] = "success"
        self.jobs["jobs"][0]["run_attempt"] = True
        with self.assertRaisesRegex(ValueError, "BASELINE_NATIVE_JOBS"):
            self.review()

    def test_extra_file_and_rehashed_wrong_evidence_rejected(self):
        self.archive = self.zip_bytes(extra=True)
        with self.assertRaisesRegex(ValueError, "BASELINE_ARCHIVE_CONTENTS"):
            self.review()
        self.evidence["run"] = "2"
        self.archive = self.zip_bytes()
        with self.assertRaisesRegex(ValueError, "BASELINE_ARTIFACT_IDENTITY"):
            self.review()

    def test_expired_artifact_and_mismatched_docs_rejected(self):
        self.artifact["expired"] = True
        with self.assertRaisesRegex(ValueError, "BASELINE_NATIVE_ARTIFACT"):
            self.review()
        self.docs["handoff"]["acceptance_sha256"] = "b"*64
        with self.assertRaisesRegex(ValueError, "BASELINE_DOC_ACCEPTANCE_MISMATCH"):
            verify_docs(self.docs)

    def test_reviewed_pin_binding_and_fallback(self):
        raw, reviewed = self.review()
        def run(review_bytes, pin):
            return reviewed_incremental_candidate(self.case.get, 214, raw, review_bytes, pin,
                                                   D, self.case.snapshot, self.case.verify, lambda x: x)
        result = run(reviewed, sha256(reviewed).hexdigest())
        self.assertEqual(result["audit_mode"], "INCREMENTAL_IMMUTABLE_CANDIDATE")
        self.assertFalse(result["incremental_baseline_authorized"])
        self.assertEqual(run(reviewed, None)["fallback_reason"], "BASELINE_PROTECTED_REVIEW_PIN")
        r = json.loads(reviewed)
        r["main_sha"] = D
        corrupt = canonical(r)
        self.assertEqual(run(corrupt, sha256(corrupt).hexdigest())["fallback_reason"],
                         "BASELINE_REVIEW_SNAPSHOT")

    def test_native_check_and_workflow_drift_rejected(self):
        original = self.get
        def tampered(path):
            value = original(path)
            if path.startswith("/commits/") and "check-runs" in path:
                value["check_runs"][0]["app"] = {"slug": "other"}
            return value
        self.get = tampered
        with self.assertRaisesRegex(ValueError, "BASELINE_NATIVE_CHECK"):
            self.review()
        def bad_workflow(path):
            if path.startswith("/contents/"):
                return {"sha": D}
            return original(path)
        self.get = bad_workflow
        with self.assertRaisesRegex(ValueError, "BASELINE_NATIVE_WORKFLOW"):
            self.review()
