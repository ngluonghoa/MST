"""Version-bound exact CI schemas and same-attempt negative tests."""
import unittest
from scripts.mst_cep002_batch import (
    main_status, native_job_status, SHARDED_WORKFLOW_BLOB, SHARDED_JOBS,
    DIAGNOSTIC_JOB, PUBLISH_JOB,
)
from test_mst_cep002_batch import fixture


class ShardedCompatibilityTests(unittest.TestCase):
    def setup_sharded(self, event="push"):
        state, data = fixture(1)
        r = state["records"][0]
        commit = r["merge"] if event == "push" else data["/pulls/100"]["head"]["sha"]
        rid = r["main_run"] if event == "push" else r["pr_run"]
        data[f"/contents/.github/workflows/ci.yml?ref={commit}"] = {"sha": SHARDED_WORKFLOW_BLOB}
        data[f"/actions/runs/{rid}"]["run_attempt"] = 2
        jobs = [{"id": rid * 100 + i, "run_id": rid, "run_attempt": 2, "head_sha": commit,
                 "name": name, "status": "completed",
                 "conclusion": "skipped" if name == (DIAGNOSTIC_JOB if event == "push" else PUBLISH_JOB)
                 else "success"} for i, name in enumerate(sorted(SHARDED_JOBS))]
        data[f"/actions/runs/{rid}/jobs?filter=latest&per_page=100"] = {
            "total_count": len(jobs), "jobs": jobs}
        data[f"/commits/{commit}/check-runs?filter=all&per_page=100&page=1"] = {
            "check_runs": [dict(j, app={"slug": "github-actions"},
                                details_url=f"https://github.com/ngluonghoa/MST/actions/runs/{rid}/job/{j['id']}")
                           for j in jobs]}
        return commit, rid, data

    def test_serial_and_sharded_exact_schema(self):
        state, data = fixture(1)
        r = state["records"][0]
        self.assertEqual(main_status(data.__getitem__, r["merge"], r["main_run"]), "SERIAL")
        sha, rid, data = self.setup_sharded()
        self.assertEqual(len(SHARDED_JOBS), 15)
        self.assertEqual(main_status(data.__getitem__, sha, rid), "SHARDED")

    def test_new_workflow_cannot_use_serial_job_set(self):
        state, data = fixture(1)
        r = state["records"][0]
        data[f"/contents/.github/workflows/ci.yml?ref={r['merge']}"]["sha"] = SHARDED_WORKFLOW_BLOB
        data[f"/actions/runs/{r['main_run']}"]["run_attempt"] = 1
        for j in data[f"/actions/runs/{r['main_run']}/jobs?filter=latest&per_page=100"]["jobs"]:
            j["run_attempt"] = 1
        with self.assertRaisesRegex(ValueError, "CEP002_MAIN_JOB_SET"):
            main_status(data.__getitem__, r["merge"], r["main_run"])

    def test_old_or_unknown_workflow_cannot_use_sharded_jobs(self):
        for blob in ("138950bd3c7c06d60de6709976f9d7a00373e105", "f" * 40):
            sha, rid, data = self.setup_sharded()
            data[f"/contents/.github/workflows/ci.yml?ref={sha}"]["sha"] = blob
            with self.assertRaises(ValueError):
                main_status(data.__getitem__, sha, rid)

    def test_sharded_rejects_mixed_attempt_and_wrong_publisher(self):
        sha, rid, data = self.setup_sharded()
        data[f"/actions/runs/{rid}/jobs?filter=latest&per_page=100"]["jobs"][0]["run_attempt"] = 1
        with self.assertRaisesRegex(ValueError, "CEP002_MIXED_RUN_ATTEMPT"):
            main_status(data.__getitem__, sha, rid)
        sha, rid, data = self.setup_sharded()
        data[f"/commits/{sha}/status"]["statuses"][0]["target_url"] = "https://github.com/ngluonghoa/MST/actions/runs/1"
        with self.assertRaisesRegex(ValueError, "CEP002_EXACT_MAIN_PUBLISHER_STATUS"):
            main_status(data.__getitem__, sha, rid)

    def test_sharded_attempt_type_is_exact_for_pr_and_main(self):
        for event in ("push", "pull_request"):
            for bad in (True, 1.0, "1", None, 0, -1, 2):
                sha, rid, data = self.setup_sharded(event)
                data[f"/actions/runs/{rid}"]["run_attempt"] = 1
                jobs = data[f"/actions/runs/{rid}/jobs?filter=latest&per_page=100"]["jobs"]
                for job in jobs:
                    job["run_attempt"] = 1
                jobs[0]["run_attempt"] = bad
                with self.subTest(event=event, bad=bad), self.assertRaisesRegex(
                        ValueError, "CEP002_MIXED_RUN_ATTEMPT"):
                    native_job_status(data.__getitem__, sha, rid, "SHARDED", event)

    def test_pr_native_job_set_and_expected_skip(self):
        sha, rid, data = self.setup_sharded("pull_request")
        native_job_status(data.__getitem__, sha, rid, "SHARDED", "pull_request")
        job = next(j for j in data[f"/actions/runs/{rid}/jobs?filter=latest&per_page=100"]["jobs"]
                   if j["name"] == PUBLISH_JOB)
        job["conclusion"] = "success"
        with self.assertRaisesRegex(ValueError, "CEP002_MAIN_JOB_EVIDENCE"):
            native_job_status(data.__getitem__, sha, rid, "SHARDED", "pull_request")
