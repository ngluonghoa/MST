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
        data[f"/contents/.github/workflows/ci.yml?ref={merge}"] = {"sha": "138950bd3c7c06d60de6709976f9d7a00373e105"}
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
                data[f"/contents/.github/workflows/ci.yml?ref={merge}"]["sha"] = "d37f6a534915bca6b7a8620832a70226c433da18"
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
        data[f"/contents/.github/workflows/ci.yml?ref={merge}"]["sha"] = "d37f6a534915bca6b7a8620832a70226c433da18"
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


from scripts.mst_cep002_batch import ledger_snapshot, native_review, NATIVE_START, GROUP_RECEIPT


class TestBatchNative(unittest.TestCase):
    def native_fixture(self, count=10):
        state, data = fixture(2)
        legacy, receipt = state["records"]
        base = data[f"/pulls/{receipt['pr']}"]["base"]["sha"]
        head = data[f"/pulls/{receipt['pr']}"]["head"]["sha"]
        governance = "a" * 39 + "b"
        # Reuse the synthetic prior successful CI evidence for a governance commit,
        # but keep its IDs distinct from the legacy and grouped receipts.
        gstate, gdata = fixture(3)
        g = gstate["records"][2]
        governance = g["merge"]
        data.update({k: v for k, v in gdata.items() if (
            k.startswith(f"/actions/runs/{g['main_run']}")
            or k.startswith(f"/commits/{governance}")
            or k == f"/contents/.github/workflows/ci.yml?ref={governance}")})
        data[f"/compare/{base}...{governance}"] = {
            "status": "ahead", "merge_base_commit": {"sha": base}}
        state["native_activation"] = {"batch_id": "test", "start_completed": 1,
            "governance_merge": governance, "governance_main_run": g["main_run"],
            "approval": "owner approved"}
        data[f"/pulls/{receipt['pr']}"]["base"]["sha"] = governance
        merge = receipt["merge"]
        data[f"/commits/{merge}"]["parents"] = [{"sha": governance}]
        items = []
        previous = governance
        for n in range(count):
            commit = head if n == count - 1 else f"{n+5000:040x}"
            tree = data[f"/commits/{merge}"]["commit"]["tree"]["sha"] if n == count - 1 else f"{n+6000:040x}"
            data[f"/commits/{commit}"] = {"sha": commit, "parents": [{"sha": previous}],
                "commit": {"tree": {"sha": tree}, "message": f"§{509+n} change"}}
            items.append({"checkpoint": 509+n, "commit": commit, "tests": ["test_example"]})
            previous = commit
        group = {k: v for k, v in receipt.items() if k != "checkpoint"}
        group.update(checkpoints=items, short_scope_reason=None if count >= 10 else "finite eligible scope")
        data["/pulls?state=open&per_page=100&page=1"] = []
        return state, data, [legacy, group]

    def test_group_accepts_shared_ci_once(self):
        state, data, records = self.native_fixture()
        r = native_review(verify(data.__getitem__, state, records))
        self.assertEqual((r["completed"], r["next_checkpoint"], r["group_count"],
                          r["bcg"], r["pre_end"], r["turn_gate"]),
                         (11, 519, 1, "PASS", "REVIEW_REQUIRED", "MEASUREMENT_ONLY"))

    def test_group_commit_or_ci_mismatch_rejected(self):
        state, data, records = self.native_fixture()
        item = records[1]["checkpoints"][3]
        data["/commits/" + item["commit"]]["parents"] = []
        with self.assertRaisesRegex(ValueError, "CEP002_GROUP_COMMIT_CHAIN"):
            verify(data.__getitem__, state, records)
        state, data, records = self.native_fixture()
        data["/actions/runs/1001"]["conclusion"] = "failure"
        with self.assertRaisesRegex(ValueError, "CEP002_EXACT_CI_REQUIRED"):
            verify(data.__getitem__, state, records)

    def test_duplicate_or_skipped_checkpoint_rejected(self):
        for field, value in (("checkpoint", 999), ("commit", f"{5000:040x}"), ("tests", [])):
            state, data, records = self.native_fixture()
            records[1]["checkpoints"][1][field] = value
            with self.assertRaisesRegex(ValueError, "CEP002_GROUP_CHECKPOINT"):
                verify(data.__getitem__, state, records)

    def test_short_group_requires_reason_and_does_not_lower_bcg(self):
        state, data, records = self.native_fixture(2)
        result = verify(data.__getitem__, state, records)
        self.assertEqual((result["completed"], result["bcg"], result["short_groups_review_required"]),
                         (3, "NOT_MET", 1))
        records[1]["short_scope_reason"] = None
        with self.assertRaisesRegex(ValueError, "CEP002_GROUP_SCOPE"):
            verify(data.__getitem__, state, records)

    def test_group_without_activation_rejected(self):
        state, data, records = self.native_fixture()
        del state["native_activation"]
        with self.assertRaisesRegex(ValueError, "CEP002_WRONG_RECEIPT_MODE"):
            verify(data.__getitem__, state, records)

    def test_ledger_activation_and_group_are_append_only(self):
        state, _, records = self.native_fixture()
        activation = state.pop("native_activation")
        state["records"] = records[:1]
        legacy = tuple((r["checkpoint"], r["pr"], r["merge"]) for r in state["records"])
        def comment(prefix, payload):
            return {"body": prefix + "```json\n" + json.dumps(payload) + "\n```"}
        comments = [comment(NATIVE_START, activation), comment(GROUP_RECEIPT,
                    {"batch_id": "test", "record": records[1]})]
        issue = {"state": "open", "comments": len(comments), "updated_at": "fixed",
                 "body": "```json\n" + json.dumps(state) + "\n```"}
        data = {"/issues/292": issue, "/issues/292/comments?per_page=100&page=1": comments}
        with patch("scripts.mst_cep002_batch.TURN_LEGACY_RECEIPTS", {"test": legacy}):
            actual, parsed, _ = ledger_snapshot(data.__getitem__, 292)
            self.assertEqual(actual["native_activation"], activation)
            self.assertEqual(parsed, records)
            comments.append(comments[0])
            with self.assertRaises(ValueError):
                ledger_snapshot(data.__getitem__, 292)

    @staticmethod
    def open_pr(number, draft=True):
        return {"number": number, "draft": draft, "head": {"sha": "e"*40},
                "base": {"sha": "f"*40}}

    def test_native_pre_end_separates_bcg_and_pending_group(self):
        state, data, records = self.native_fixture(2)
        data["/pulls?state=open&per_page=100&page=1"] = [
            self.open_pr(8), self.open_pr(274, False), self.open_pr(25)]
        r = native_review(verify(data.__getitem__, state, records))
        self.assertEqual((r["completed"], r["next_checkpoint"], r["bcg"], r["pre_end"]),
                         (3, 511, "NOT_MET", "REVIEW_REQUIRED"))
        self.assertEqual([p["pr"] for p in r["parked_drafts"]], [8, 25])
        self.assertEqual([p["pr"] for p in r["active_open_prs"]], [274])
        self.assertEqual(r["active_open_prs"][0]["head"], "e"*40)
        self.assertEqual(r["directive"], "RECONCILE_AND_CONTINUE_OR_REPORT_REAL_BLOCKER")
        self.assertFalse(r["may_close_automatically"])

    def test_native_parked_drafts_do_not_hide_new_drafts_or_reactivated_prs(self):
        state, data, records = self.native_fixture()
        data["/pulls?state=open&per_page=100&page=1"] = [
            self.open_pr(8, False), self.open_pr(17), self.open_pr(300)]
        r = native_review(verify(data.__getitem__, state, records))
        self.assertEqual(r["bcg"], "PASS")
        self.assertEqual(r["pre_end"], "REVIEW_REQUIRED")
        self.assertEqual([p["pr"] for p in r["active_open_prs"]], [8, 300])
        self.assertEqual([p["pr"] for p in r["parked_drafts"]], [17])

    def test_native_main_ahead_is_reported_not_counted(self):
        state, data, records = self.native_fixture()
        old = records[-1]["merge"]
        new = "b"*40
        data["/branches/main"]["commit"]["sha"] = new
        data[f"/compare/{old}...{new}"] = {
            "status": "ahead", "merge_base_commit": {"sha": old}}
        r = native_review(verify(data.__getitem__, state, records))
        self.assertFalse(r["main_matches_ledger"])
        self.assertEqual(r["last_verified_ledger_main"], old)
        self.assertEqual(r["main_sha"], new)
        self.assertEqual(r["completed"], 11)
        self.assertEqual(r["pre_end"], "REVIEW_REQUIRED")
        data[f"/compare/{old}...{new}"]["status"] = "diverged"
        with self.assertRaisesRegex(ValueError, "CEP002_MAIN_ANCESTRY"):
            verify(data.__getitem__, state, records)

    def test_native_pending_inventory_paginates_and_fails_closed(self):
        state, data, records = self.native_fixture()
        root = "/pulls?state=open&per_page=100&page="
        data[root+"1"] = [self.open_pr(n) for n in range(300, 400)]
        data[root+"2"] = [self.open_pr(8)]
        r = native_review(verify(data.__getitem__, state, records))
        self.assertEqual(len(r["active_open_prs"]), 100)
        self.assertEqual(r["parked_drafts"][0]["pr"], 8)
        for bad in ([self.open_pr(300)], [{"number": 8, "draft": True}], None):
            data[root+"2"] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                verify(data.__getitem__, state, records)

    def test_native_pending_inventory_rejects_malformed_pr_shapes(self):
        state, data, records = self.native_fixture()
        path = "/pulls?state=open&per_page=100&page=1"
        bad_rows = (None, [], 1, "not a PR",
                    dict(self.open_pr(8), head=None),
                    dict(self.open_pr(8), base=[]),
                    dict(self.open_pr(8), head={"sha": True}),
                    dict(self.open_pr(8), draft=1))
        for bad in bad_rows:
            data[path] = [bad]
            with self.subTest(bad=bad), self.assertRaisesRegex(
                    ValueError, "CEP002_OPEN_PR_IDENTITY"):
                verify(data.__getitem__, state, records)

    def test_native_review_requires_exact_ledger_sha_and_boolean_match(self):
        state, data, records = self.native_fixture()
        snapshot = verify(data.__getitem__, state, records)
        self.assertEqual(native_review(snapshot)["pre_end"], "REVIEW_REQUIRED")
        for field, bad in (("last_verified_ledger_main", None),
                           ("last_verified_ledger_main", "x" * 40),
                           ("last_verified_ledger_main", True),
                           ("main_matches_ledger", 1),
                           ("main_matches_ledger", None)):
            with self.subTest(field=field, bad=bad), self.assertRaisesRegex(
                    ValueError, "CEP002_NATIVE_REVIEW_SNAPSHOT"):
                native_review(dict(snapshot, **{field: bad}))

    def test_native_review_does_not_promote_unverified_snapshot(self):
        for b in ({"pre_end": "NOT_MET"}, {"pre_end": "REVIEW_REQUIRED"}):
            with self.assertRaisesRegex(ValueError, "CEP002_NATIVE_REVIEW_SNAPSHOT"):
                native_review(b)
