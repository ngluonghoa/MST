"""Exact V2 CI schema, legacy compatibility and same-attempt fail-closed tests."""
import unittest
from scripts.mst_cep002_batch import (
    workflow_schema, native_job_status, V2_WORKFLOW_BLOB, V2_JOBS,
    V2_PREFLIGHT_JOB, SHARDED_WORKFLOW_BLOB, SHARDED_JOBS,
    PUBLISH_JOB, DIAGNOSTIC_JOB, STATUS_CONTEXT,
)

HEAD = "a"*40
RUN = 123


def fixture(schema="V2", event="push"):
    names = V2_JOBS if schema == "V2" else SHARDED_JOBS
    blob = V2_WORKFLOW_BLOB if schema == "V2" else SHARDED_WORKFLOW_BLOB
    jobs = [{"id": i+1, "name": name, "run_id": RUN, "run_attempt": 2,
             "head_sha": HEAD, "status": "completed",
             "conclusion": "skipped" if name == (DIAGNOSTIC_JOB if event == "push" else PUBLISH_JOB) else "success"}
            for i, name in enumerate(sorted(names))]
    checks = [dict(j, app={"slug": "github-actions"},
                   details_url=f"https://github.com/ngluonghoa/MST/actions/runs/{RUN}/job/{j['id']}")
              for j in jobs]
    return {f"/contents/.github/workflows/ci.yml?ref={HEAD}": {"sha": blob},
            f"/actions/runs/{RUN}": {"run_attempt": 2},
            f"/actions/runs/{RUN}/jobs?filter=latest&per_page=100": {"total_count": len(jobs), "jobs": jobs},
            f"/commits/{HEAD}/check-runs?filter=all&per_page=100&page=1": {"check_runs": checks},
            f"/commits/{HEAD}/status": {"statuses": [{"context": STATUS_CONTEXT, "state": "success",
                 "target_url": f"https://github.com/ngluonghoa/MST/actions/runs/{RUN}"}]}}


class V2NativeSchemaTests(unittest.TestCase):
    def test_exact_v2_and_previous_sharded_both_events(self):
        for schema in ("V2", "SHARDED"):
            for event in ("push", "pull_request"):
                with self.subTest(schema=schema, event=event):
                    data = fixture(schema, event)
                    self.assertEqual(workflow_schema(data.__getitem__, HEAD), schema)
                    native_job_status(data.__getitem__, HEAD, RUN, schema, event)

    def test_unknown_blob_rejected(self):
        data = fixture()
        data[f"/contents/.github/workflows/ci.yml?ref={HEAD}"]["sha"] = "f"*40
        with self.assertRaisesRegex(ValueError, "WORKFLOW_IDENTITY"):
            workflow_schema(data.__getitem__, HEAD)

    def test_preflight_missing_or_extra_job_rejected(self):
        for extra in (False, True):
            data = fixture()
            row = data[f"/actions/runs/{RUN}/jobs?filter=latest&per_page=100"]
            if extra:
                row["jobs"].append(dict(row["jobs"][0], id=99, name="unexpected"))
            else:
                row["jobs"] = [j for j in row["jobs"] if j["name"] != V2_PREFLIGHT_JOB]
            row["total_count"] = len(row["jobs"])
            with self.assertRaisesRegex(ValueError, "MAIN_JOB_SET"):
                native_job_status(data.__getitem__, HEAD, RUN, "V2", "push")

    def test_preflight_failure_skip_or_mixed_attempt_rejected(self):
        for field, value, reason in (("conclusion", "failure", "MAIN_JOB_EVIDENCE"),
                                     ("conclusion", "skipped", "MAIN_JOB_EVIDENCE"),
                                     ("run_attempt", 1, "MIXED_RUN_ATTEMPT")):
            data = fixture()
            row = data[f"/actions/runs/{RUN}/jobs?filter=latest&per_page=100"]
            next(j for j in row["jobs"] if j["name"] == V2_PREFLIGHT_JOB)[field] = value
            with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, reason):
                native_job_status(data.__getitem__, HEAD, RUN, "V2", "push")

    def test_preflight_check_and_exact_main_status_required(self):
        data = fixture()
        checks = data[f"/commits/{HEAD}/check-runs?filter=all&per_page=100&page=1"]["check_runs"]
        next(j for j in checks if j["name"] == V2_PREFLIGHT_JOB)["details_url"] = "https://example.invalid"
        with self.assertRaisesRegex(ValueError, "NATIVE_MAIN_STATUS"):
            native_job_status(data.__getitem__, HEAD, RUN, "V2", "push")
        data = fixture()
        data[f"/commits/{HEAD}/status"]["statuses"] = []
        with self.assertRaisesRegex(ValueError, "EXACT_MAIN_PUBLISHER_STATUS"):
            native_job_status(data.__getitem__, HEAD, RUN, "V2", "push")
