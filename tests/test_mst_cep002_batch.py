"""Synthetic CEP-002 checks; no network, no live issue modification."""
import copy
import json
import unittest
from unittest.mock import patch, MagicMock

from scripts.mst_cep002_batch import api, ledger, verify, main_status, PUBLISH_JOB, DIAGNOSTIC_JOB, STATUS_CONTEXT


def fixture(count):
    state = {"schema": "MST_CEP_002_V1", "batch_id": "test", "start": 508,
             "target": 10, "anchor": "a" * 40, "records": []}
    data = {}
    previous = state["anchor"]
    for i in range(count):
        pr, pr_run, main_run = i + 100, i + 1000, i + 2000
        head, merge, tree = (f"{i+100:040x}", f"{i+200:040x}", f"{i+300:040x}")
        state["records"].append({"checkpoint": 508 + i, "pr": pr, "pr_run": pr_run,
                                 "main_run": main_run, "merge": merge,
                                 "handoff_receipt": "CAS readback attested"})
        data[f"/pulls/{pr}"] = {"number": pr, "merged": True, "merge_commit_sha": merge,
                              "head": {"sha": head}, "base": {"sha": previous, "ref": "main"}}
        for rid, event, h in ((pr_run, "pull_request", head), (main_run, "push", merge)):
            data[f"/actions/runs/{rid}"] = {"id": rid, "event": event, "head_sha": h,
                                            "path": ".github/workflows/ci.yml",
                                            "status": "completed", "conclusion": "success",
                                            "head_branch": "main"}
        data[f"/commits/{merge}"] = {"sha": merge, "parents": [{"sha": previous}],
                                    "commit": {"tree": {"sha": tree}}}
        data[f"/commits/{head}"] = {"sha": head, "commit": {"tree": {"sha": tree}}}
        names = ("Contract, source-boundary and wheel checks",
                 "unittest (3.11)", "unittest (3.12)", PUBLISH_JOB, DIAGNOSTIC_JOB)
        jobs = [{"id": main_run * 10 + k, "name": name, "head_sha": merge,
                 "run_id": main_run, "status": "completed",
                 "conclusion": "skipped" if name == DIAGNOSTIC_JOB else "success"}
                for k, name in enumerate(names)]
        data[f"/actions/runs/{main_run}/jobs?filter=latest&per_page=100"] = {
            "total_count": 5, "jobs": jobs}
        data[f"/commits/{merge}/check-runs?filter=all&per_page=100&page=1"] = {
            "check_runs": [dict(j, app={"slug": "github-actions"},
                                details_url=f"https://github.com/ngluonghoa/MST/actions/runs/{main_run}/job/{j['id']}")
                           for j in jobs]}
        data[f"/commits/{merge}/status"] = {"statuses": [{"context": STATUS_CONTEXT,
            "state": "success", "target_url": f"https://github.com/ngluonghoa/MST/actions/runs/{main_run}"}]}
        previous = merge
    data["/branches/main"] = {"commit": {"sha": previous}}
    data["/pulls?state=open&per_page=1"] = []
    return state, data


class TestCEP002(unittest.TestCase):
    def test_below_target_cannot_close(self):
        state, data = fixture(3)
        r = verify(data.__getitem__, state, state["records"])
        self.assertEqual((r["completed"], r["remaining"], r["next_checkpoint"]), (3, 7, 511))
        self.assertEqual(r["bcg"], "NOT_MET")
        self.assertFalse(r["may_close_automatically"])

    def test_ten_and_eleven_are_valid_but_review_required(self):
        for count in (10, 11):
            state, data = fixture(count)
            r = verify(data.__getitem__, state, state["records"])
            self.assertEqual(r["bcg"], "PASS")
            self.assertEqual(r["pre_end"], "REVIEW_REQUIRED")
            self.assertFalse(r["may_close_automatically"])

    def test_no_skip_duplicate_or_fake_receipt(self):
        state, data = fixture(3)
        for field, value in (("checkpoint", 512), ("pr", 100),
                             ("pr_run", 1000), ("handoff_receipt", "")):
            records = copy.deepcopy(state["records"])
            records[1][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify(data.__getitem__, state, records)

    def test_no_count_pending_or_wrong_exact_ci(self):
        for field, value in (("status", "in_progress"), ("head_sha", "f"*40),
                             ("event", "push"), ("conclusion", "failure")):
            state, data = fixture(1)
            data["/actions/runs/1000"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify(data.__getitem__, state, state["records"])

    def test_no_count_wrong_squash_or_native_status(self):
        state, data = fixture(1)
        merge = state["records"][0]["merge"]
        data["/commits/"+merge]["parents"] = []
        with self.assertRaises(ValueError):
            verify(data.__getitem__, state, state["records"])
        state, data = fixture(1)
        data["/commits/"+merge+"/check-runs?filter=all&per_page=100&page=1"]["check_runs"] = []
        with self.assertRaises(ValueError):
            verify(data.__getitem__, state, state["records"])

    def test_main_job_and_native_run_identity(self):
        for field, value in (("run_id", 999), ("head_sha", "f"*40),
                             ("conclusion", "failure"), ("name", "wrong")):
            state, data = fixture(1)
            data["/actions/runs/2000/jobs?filter=latest&per_page=100"]["jobs"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                verify(data.__getitem__, state, state["records"])
        state, data = fixture(1)
        merge = state["records"][0]["merge"]
        checks = data[f"/commits/{merge}/check-runs?filter=all&per_page=100&page=1"]["check_runs"]
        checks[0]["details_url"] = "https://github.com/ngluonghoa/MST/actions/runs/999/job/20000"
        with self.assertRaises(ValueError):
            verify(data.__getitem__, state, state["records"])


    def test_duplicate_job_id_rejected(self):
        state, data = fixture(1)
        jobs = data["/actions/runs/2000/jobs?filter=latest&per_page=100"]["jobs"]
        jobs[1]["id"] = jobs[0]["id"]
        with self.assertRaisesRegex(ValueError, "CEP002_MAIN_JOB_EVIDENCE"):
            verify(data.__getitem__, state, state["records"])

    def test_native_checks_paginate_and_ignore_other_workflows(self):
        for legacy in (False, True):
            state, data = fixture(1)
            merge = state["records"][0]["merge"]
            root = f"/commits/{merge}/check-runs?filter=all&per_page=100&page="
            checks = data[root+"1"]["check_runs"]
            if legacy:
                jobs = data["/actions/runs/2000/jobs?filter=latest&per_page=100"]
                jobs["jobs"] = jobs["jobs"][:3]
                jobs["total_count"] = 3
                checks = checks[:3]
                del data[f"/commits/{merge}/status"]
            data[root+"1"] = {"check_runs": [{"id": i+1} for i in range(99)] + checks[:1]}
            data[root+"2"] = {"check_runs": checks[1:]}
            with self.subTest(legacy=legacy), patch(
                    "scripts.mst_cep002_batch.LEGACY_MAIN_SHAS",
                    frozenset((merge,)) if legacy else frozenset()):
                self.assertEqual(verify(data.__getitem__, state, state["records"])["completed"], 1)

    def test_duplicate_matching_native_check_across_pages_rejected(self):
        state, data = fixture(1)
        merge = state["records"][0]["merge"]
        root = f"/commits/{merge}/check-runs?filter=all&per_page=100&page="
        checks = data[root+"1"]["check_runs"]
        data[root+"1"] = {"check_runs": [{"id": i+1} for i in range(99)] + checks[:1]}
        data[root+"2"] = {"check_runs": checks}
        with self.assertRaisesRegex(ValueError, "CEP002_DUPLICATE_NATIVE_CHECK"):
            verify(data.__getitem__, state, state["records"])

    def test_native_check_page_shape_rejected(self):
        for invalid in (None, {}, [{"id": i+1} for i in range(101)]):
            state, data = fixture(1)
            merge = state["records"][0]["merge"]
            data[f"/commits/{merge}/check-runs?filter=all&per_page=100&page=1"]["check_runs"] = invalid
            with self.subTest(invalid_type=type(invalid)), self.assertRaisesRegex(
                    ValueError, "CEP002_NATIVE_CHECK_PAGE"):
                verify(data.__getitem__, state, state["records"])

    def test_native_check_search_bounded_and_fails_closed(self):
        state, data = fixture(1)
        merge = state["records"][0]["merge"]
        prefix = f"/commits/{merge}/check-runs?filter=all&per_page=100&page="
        pages = []
        def get(path):
            if path.startswith(prefix):
                pages.append(int(path[len(prefix):]))
                return {"check_runs": [{"id": i+1} for i in range(100)]}
            return data[path]
        with self.assertRaisesRegex(ValueError, "CEP002_NATIVE_MAIN_STATUS"):
            main_status(get, merge, 2000)
        self.assertEqual(pages, list(range(1, 101)))

    def test_new_publisher_exact_target_required(self):
        state, data = fixture(1)
        merge = state["records"][0]["merge"]
        status = data[f"/commits/{merge}/status"]["statuses"][0]
        status["target_url"] = "https://github.com/ngluonghoa/MST/actions/runs/999"
        with self.assertRaisesRegex(ValueError, "CEP002_EXACT_MAIN_PUBLISHER_STATUS"):
            verify(data.__getitem__, state, state["records"])

    def test_historical_receipt_keeps_three_job_evidence_only_for_pinned_sha(self):
        state, data = fixture(1)
        merge = state["records"][0]["merge"]
        jobdoc = data["/actions/runs/2000/jobs?filter=latest&per_page=100"]
        jobdoc["jobs"] = jobdoc["jobs"][:3]
        jobdoc["total_count"] = 3
        del data[f"/commits/{merge}/status"]
        with self.assertRaisesRegex(ValueError, "CEP002_MAIN_JOB_SET"):
            verify(data.__getitem__, state, state["records"])
        with patch("scripts.mst_cep002_batch.LEGACY_MAIN_SHAS", frozenset((merge,))):
            self.assertEqual(verify(data.__getitem__, state, state["records"])["completed"], 1)

    def test_open_pr_blocks_pre_end(self):
        state, data = fixture(10)
        data["/pulls?state=open&per_page=1"] = [{"number": 999}]
        r = verify(data.__getitem__, state, state["records"])
        self.assertEqual(r["bcg"], "PASS")
        self.assertEqual(r["pre_end"], "NOT_MET")

    def test_ledger_resume_and_target_floor(self):
        state, _ = fixture(2)
        record = state["records"].pop()
        issue = {"state": "open", "comments": 1, "updated_at": "fixed",
                 "body": "```json\n"+json.dumps(state)+"\n```"}
        payload = {"batch_id": state["batch_id"], "record": record}
        comments = [{"body": "MST-CEP-002 RECEIPT\n```json\n"+json.dumps(payload)+"\n```"}]
        data = {"/issues/214": issue, "/issues/214/comments?per_page=100&page=1": comments}
        legacy = tuple((r["checkpoint"], r["pr"], r["merge"])
                       for r in state["records"] + [record])
        with patch("scripts.mst_cep002_batch.TURN_LEGACY_RECEIPTS", {"test": legacy}):
            actual, records = ledger(data.__getitem__, 214)
        self.assertEqual(actual["target"], 10)
        self.assertEqual(len(records), 2)
        state["target"] = 9
        issue["body"] = "```json\n"+json.dumps(state)+"\n```"
        with self.assertRaises(ValueError):
            ledger(data.__getitem__, 214)

    def test_no_closed_ledger_or_wrong_batch(self):
        state, _ = fixture(1)
        issue = {"state": "closed", "comments": 0, "updated_at": "fixed",
                 "body": "```json\n"+json.dumps(state)+"\n```"}
        with self.assertRaises(ValueError):
            ledger(lambda _: issue, 214)
        issue["state"] = "open"
        issue["comments"] = 1
        data = {"/issues/214": issue, "/issues/214/comments?per_page=100&page=1": [
            {"body": "MST-CEP-002 RECEIPT\n```json\n"+
             json.dumps({"batch_id": "other", "record": state["records"][0]})+"\n```"}]}
        with self.assertRaises(ValueError):
            ledger(data.__getitem__, 214)

    def test_https_transport_fixed_host_no_redirect(self):
        with patch("scripts.mst_cep002_batch.HTTPSConnection") as factory:
            conn = factory.return_value
            response = MagicMock()
            response.status = 200
            response.read.return_value = b'{"ok": true}'
            conn.getresponse.return_value = response
            with patch.dict("os.environ", {"GH_TOKEN": "synthetic"}, clear=True):
                self.assertEqual(api("/issues/214"), {"ok": True})
            factory.assert_called_once_with("api.github.com", timeout=30)
            self.assertEqual(conn.request.call_args.args, ("GET", "/repos/ngluonghoa/MST/issues/214"))
            self.assertEqual(conn.request.call_args.kwargs["headers"]["Authorization"], "Bearer synthetic")
            conn.close.assert_called_once()
            response.status = 302
            with self.assertRaisesRegex(ValueError, "CEP002_GITHUB_HTTP_302"):
                api("/issues/214")
            with self.assertRaisesRegex(ValueError, "CEP002_API_PATH"):
                api("//other.example")
