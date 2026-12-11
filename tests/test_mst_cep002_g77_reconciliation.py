"""Regression against exact, read-back historical G77 evidence; offline only."""
import copy
import json
import unittest
from unittest.mock import patch

from scripts.mst_cep002_batch import (
    g77_record_matches, validate_g77_receipt_comment, verify_group_chain, verify,
)

RECORD = json.loads(r'''{"pr":396,"pr_run":48524627393,"main_run":48526908141,"merge":"d106c320e8799ee3b1b1fd147b9275463059a182","handoff_receipt":"Four canonical revision-guarded identical readbacks G77: 1gRA-FF4qT_Fqtp_dKvBXY9yv2zw3zBeZOSwuK9Lf5JY@AHj4eMT8UXGcr261LtPof4AUjRtfLGP2R5YZV-k-BLIEWc2kiw-eoiNQGkAIvGr4b7-UD5T6ua3FFiIO7ko6J17y8IdiMYlC6Yf_Qgb945NF; 1csxFHTtHmLoqoms_785Rj1_jsW5feFSFmEQ0OQSgJf4@AIABs5-hH2jF8gc0qVf8t75VbJm50chfp7hRdmOjuhP-oNTI8KSyoacjKPyyDl1URAygj1CDivfY6tP6RQFhEag6ru65qvPdO36D88SSnS0l; 1LQFptu7Mj1TCvMEhJIOViaJQdhACobi4N05rA9QbX1A@AHj4eMTaIQRrd3Zdp-2rg6D6jgzsmNl4_6Ca8-8h9OHGWnRHFIvIiV_im5R6bIheIUPSyNCAKLGUGH2iWkc0ZJ5YWH0vYCLiij7S3_VPwWYR; 1d3NnoA3soPqe9OuLFLp8c1NjiUBHIW29J06qkoXn3C0@AHj4eMSY-ZKL8zoDRpdCqoQrov3SP7M5hdbnNEfOJ5bXEpFDZawA7M-aP2VHb-3L_eF6QkHVU6KV4V7GdfErIIe2TpWGM3QSJfvRgnh_r0x9. Exact PR/Main SUCCESS15/1 expected event skip, publisher149089871800 exact mst/main-push-full-ci target48526908141. All32 original ZIP native SHA256/CRC,32 embedded DB integrity/has_arcs,16/16 corresponding raw DB/ordered selection/outcome parity,4443 PASS each Python including20 G77 regression methods, outcome4510be08d53a85d27900e97f0cef3a0da0fe8aee6263a7ca717964f0381a408f, exact coverage91.03738829797284%,276 wheel members parity,type2792 baseline/current new/scope0 mutation9/9 Bandit medium/high/errors0 H2/H3 PASS. Ten exact commits/own regression files and adjacent compares verified. Premerge Hosted48524770340 BCG PASS806 on old main; new current suffix audit required. No waiver.","checkpoints":[{"checkpoint":1314,"commit":"c2ad5041aa46d142368a21370aaaef9707011719","tests":["tests/test_mst_remote_mcp_1314.py"]},{"checkpoint":1315,"commit":"4a92ee850ef1ffc2edc9bcb8eb84a034f33fd78a","tests":["tests/test_mst_remote_mcp_1315.py"]},{"checkpoint":1316,"commit":"cf183144ded11dc85a3653d23c865af17ec5af23","tests":["tests/test_mst_remote_mcp_1316.py"]},{"checkpoint":1317,"commit":"dd78ff48f65f2499fbc69d73df0c552bdcfdec81","tests":["tests/test_mst_remote_mcp_1317.py"]},{"checkpoint":1318,"commit":"57ed95f3f1d921eaaf626eb8753885ab8d7e3684","tests":["tests/test_mst_remote_mcp_1318.py"]},{"checkpoint":1319,"commit":"8fba5baad713c958a175ffe6b991bd5212d12657","tests":["tests/test_mst_remote_mcp_1319.py"]},{"checkpoint":1320,"commit":"6d6a4c029d9ea01cf38a41584aabcf0c9502e66e","tests":["tests/test_mst_remote_mcp_1320.py"]},{"checkpoint":1321,"commit":"481f34b1af89b6443dd8ddf444262bf7de4eae37","tests":["tests/test_mst_remote_mcp_1321.py"]},{"checkpoint":1322,"commit":"eded2e6e99e4626decbadf3b5e4db1e1a98467bc","tests":["tests/test_mst_remote_mcp_1322.py"]},{"checkpoint":1323,"commit":"606507cb2b0f414fa6c1cce7ce3f3181ff43ec63","tests":["tests/test_mst_remote_mcp_1323.py"]}],"short_scope_reason":null}''')
BASE = "de5b153e56e4387d215cc00716e5a04204296f4a"
HEAD = "606507cb2b0f414fa6c1cce7ce3f3181ff43ec63"
MERGE = "d106c320e8799ee3b1b1fd147b9275463059a182"
BATCH = "MST-508-001"
ROWS = (
    ("c2ad5041aa46d142368a21370aaaef9707011719", "de5b153e56e4387d215cc00716e5a04204296f4a", "cb89ab802a22b11baf159d49ffcd3512fbbca604",
     "MST §1314: bind negotiated session across exposed page handles"),
    ("4a92ee850ef1ffc2edc9bcb8eb84a034f33fd78a", "c2ad5041aa46d142368a21370aaaef9707011719", "7899b21f0e5688b2cab38cb40b331ed12eab4331",
     "MST §1315: distinguish primitive types in detached authorization pins"),
    ("cf183144ded11dc85a3653d23c865af17ec5af23", "4a92ee850ef1ffc2edc9bcb8eb84a034f33fd78a", "7ab499819e851de2fbcecba63fbc6cd3b8c66ac0",
     "MST §1316: bind standalone dynamic-registration guard to original intent"),
    ("dd78ff48f65f2499fbc69d73df0c552bdcfdec81", "cf183144ded11dc85a3653d23c865af17ec5af23", "b9def747ca8bc59c89ed733b9994083401f65c7c",
     "MST §1317: bind standalone callback consumer to issued authorization"),
    ("57ed95f3f1d921eaaf626eb8753885ab8d7e3684", "dd78ff48f65f2499fbc69d73df0c552bdcfdec81", "ef2fbbcdfe32b611f1e6798dc4ee118245ce0c94",
     "MST §1318: bind standalone refresh guard to lease and exact intent"),
    ("8fba5baad713c958a175ffe6b991bd5212d12657", "57ed95f3f1d921eaaf626eb8753885ab8d7e3684", "23fde4f83edebfb18ecfd95dac437dc742f60ed7",
     "MST §1319: reject rollback across standalone refresh request and response"),
    ("6d6a4c029d9ea01cf38a41584aabcf0c9502e66e", "8fba5baad713c958a175ffe6b991bd5212d12657", "1c557f920f43b0c487e0a7065297ccc6d625f39b",
     "MST §1320: pin standalone inventory guard against coherent page and session drift"),
    ("481f34b1af89b6443dd8ddf444262bf7de4eae37", "6d6a4c029d9ea01cf38a41584aabcf0c9502e66e", "a032ddbc24f2e24600fff6cbafb4d0127d2cc552",
     "MST §1321: reject rollback across standalone inventory page chronology"),
    ("eded2e6e99e4626decbadf3b5e4db1e1a98467bc", "481f34b1af89b6443dd8ddf444262bf7de4eae37", "f862e703b3d3483d4238b125d1a2602a5b22b22f",
     "MST §1322: revalidate caller response envelope at consumption"),
    ("606507cb2b0f414fa6c1cce7ce3f3181ff43ec63", "eded2e6e99e4626decbadf3b5e4db1e1a98467bc", "d4715d55d12bfa6bdf13302691f580d118df1925",
     "MST §1323: reject equal-valued mutable read wire and retain exact typed request"),
)


def fixture():
    data = {"/commits/" + BASE: {"commit": {"tree": {"sha": "a226e3901921c384265166ac4e2425a9ccc5dedb"}}}}}
    for commit, parent, tree, title in ROWS:
        data["/commits/" + commit] = {"sha": commit, "parents": [{"sha": parent}],
            "commit": {"tree": {"sha": tree}, "message": title}}
    return data


class G77HistoricalReconciliationTests(unittest.TestCase):
    def chain(self, data, record=None, batch=BATCH, base=BASE, head=HEAD):
        if record is None:
            record = copy.deepcopy(RECORD)
        verify_group_chain(data.__getitem__, record["checkpoints"], base, head,
                           batch_id=batch, record=record)

    def test_original_receipt_and_chain(self):
        self.assertTrue(g77_record_matches(RECORD))
        validate_g77_receipt_comment(214, BATCH, 7593775697, RECORD)
        self.chain(fixture())

    def test_copied_receipt_or_wrong_ledger_denied(self):
        for issue, batch, comment in ((215, BATCH, 7593775697),
                                      (214, "other", 7593775697),
                                      (214, BATCH, 7593775698)):
            with self.assertRaisesRegex(ValueError, "CEP002_G77_RECEIPT_IDENTITY"):
                validate_g77_receipt_comment(issue, batch, comment, RECORD)
        validate_g77_receipt_comment(214, BATCH, None, {"pr": 397})

    def test_any_record_field_drift_denied(self):
        for name, value in (("pr", 397), ("pr_run", 1), ("main_run", 2),
                            ("merge", "a"*40), ("handoff_receipt", "changed"),
                            ("short_scope_reason", "changed")):
            record = dict(RECORD, **{name: value})
            with self.assertRaisesRegex(ValueError, "CEP002_G77_RECEIPT_IDENTITY"):
                validate_g77_receipt_comment(214, BATCH, 7593775697, record)
        record = copy.deepcopy(RECORD)
        record["checkpoints"][0]["tests"] = ["different"]
        with self.assertRaisesRegex(ValueError, "CEP002_G77_RECEIPT_IDENTITY"):
            self.chain(fixture(), record)

    def test_exact_context_and_title_required(self):
        for kwargs in ({"batch": "other"}, {"base": "b"*40}, {"head": "c"*40}):
            with self.assertRaisesRegex(ValueError, "CEP002_G77_RECEIPT_IDENTITY"):
                self.chain(fixture(), **kwargs)
        for field in ("title", "parent", "tree", "sha"):
            data = fixture()
            row = data["/commits/" + ROWS[4][0]]
            if field == "title":
                row["commit"]["message"] += " changed"
            elif field == "parent":
                row["parents"] = [{"sha": "a"*40}]
            elif field == "tree":
                row["commit"]["tree"]["sha"] = "a"*40
            else:
                row["sha"] = "a"*40
            with self.assertRaisesRegex(ValueError, "CEP002_GROUP_COMMIT_CHAIN"):
                self.chain(data)

    def test_new_groups_still_require_canonical_subjects(self):
        data = fixture()
        with self.assertRaisesRegex(ValueError, "CEP002_GROUP_COMMIT_CHAIN"):
            verify_group_chain(data.__getitem__, RECORD["checkpoints"], BASE, HEAD)
        with self.assertRaisesRegex(ValueError, "CEP002_GROUP_COMMIT_CHAIN"):
            self.chain(data, dict(RECORD, pr=397))
        for i, (commit, _, _, _) in enumerate(ROWS, 1314):
            data["/commits/" + commit]["commit"]["message"] = f"§{i} canonical"
        verify_group_chain(data.__getitem__, RECORD["checkpoints"], BASE, HEAD)

    def test_historical_subject_exception_does_not_bypass_ci(self):
        data = fixture()
        anchor = "f"*40
        data["/compare/" + anchor + "..." + BASE] = {
            "status":"ahead", "merge_base_commit":{"sha":anchor}}
        data["/pulls/396"] = {"number":396, "merged":True, "merge_commit_sha":MERGE,
            "base":{"sha":BASE,"ref":"main"}, "head":{"sha":HEAD}}
        data["/commits/" + MERGE] = {"sha":MERGE,"parents":[{"sha":BASE}],
            "commit":{"tree":{"sha":ROWS[-1][2]}}}
        data["/branches/main"] = {"commit":{"sha":MERGE}}
        data["/pulls?state=open&per_page=100&page=1"] = []
        state = {"batch_id":BATCH,"start":1314,"target":10,"anchor":anchor,
            "native_activation":{"start_completed":0,"governance_merge":BASE,
                "governance_main_run":123}}
        with patch("scripts.mst_cep002_batch.successful_run") as runs, \
             patch("scripts.mst_cep002_batch.main_status", return_value="V2"), \
             patch("scripts.mst_cep002_batch.workflow_schema", return_value="V2"), \
             patch("scripts.mst_cep002_batch.native_job_status") as jobs:
            result = verify(data.__getitem__, state, [copy.deepcopy(RECORD)])
            self.assertEqual(result["completed"],10)
            runs.assert_any_call(data.__getitem__, RECORD["pr_run"], "pull_request", HEAD)
            runs.assert_any_call(data.__getitem__, RECORD["main_run"], "push", MERGE)
            jobs.assert_called_once_with(data.__getitem__,HEAD,RECORD["pr_run"],"V2","pull_request")
            runs.side_effect = [None, ValueError("CI_REQUIRED")]
            with self.assertRaisesRegex(ValueError,"CI_REQUIRED"):
                verify(data.__getitem__, state, [copy.deepcopy(RECORD)])

    def test_base_tree_and_trailing_repair_denied(self):
        data = fixture()
        data["/commits/" + BASE]["commit"]["tree"]["sha"] = "a"*40
        with self.assertRaisesRegex(ValueError, "CEP002_G77_BASE_TREE"):
            self.chain(data)
        with self.assertRaisesRegex(ValueError, "CEP002_G77_RECEIPT_IDENTITY"):
            self.chain(fixture(), head="a"*40)
        data = fixture()
        for n, (commit, _, _, _) in enumerate(ROWS, 1314):
            data["/commits/" + commit]["commit"]["message"] = f"§{n} canonical"
        with self.assertRaisesRegex(ValueError, "CEP002_GROUP_HEAD"):
            verify_group_chain(data.__getitem__, RECORD["checkpoints"], BASE, "a"*40)

    def test_existing_admission_rejects_every_g77_subject_before_publication(self):
        from scripts.mst_ci_admission import CheckpointCommit, validate_batch
        from dataclasses import replace
        original = tuple(CheckpointCommit(n, commit, parent, tree, subject,
                    (f"tests/test_mst_remote_mcp_{n}.py",))
                    for n, (commit, parent, tree, subject) in enumerate(ROWS, 1314))
        canonical = tuple(replace(c, subject=f"§{c.number} canonical") for c in original)
        self.assertEqual(validate_batch(BASE, "a226e3901921c384265166ac4e2425a9ccc5dedb", 1314, 1323, canonical), HEAD)
        for i, bad in enumerate(original):
            with self.assertRaisesRegex(ValueError, "CI_ADMISSION_COMMIT_CHAIN"):
                validate_batch(BASE, "a226e3901921c384265166ac4e2425a9ccc5dedb", 1314, 1323,
                               canonical[:i] + (bad,) + canonical[i+1:])
