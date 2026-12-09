"""Exact owner-approved G68 reconciliation; offline synthetic API responses."""
import copy
import json
import unittest
from unittest.mock import patch

from scripts.mst_cep002_batch import (
    g68_record_matches, validate_g68_receipt_comment, verify_group_chain, verify,
)

RECORD = json.loads(r'''{"checkpoints":[{"checkpoint":1229,"commit":"f7752d8489ff379187cc76f1b052ce59bb994607","tests":["tests/test_mst_remote_mcp_1229.py"]},{"checkpoint":1230,"commit":"5e013246c71194a0e8ff9da552a0517fcb7f2593","tests":["tests/test_mst_remote_mcp_1230.py"]},{"checkpoint":1231,"commit":"c0c3616cbeb14fc371581822dc6cc841828e5308","tests":["tests/test_mst_remote_mcp_1231.py"]},{"checkpoint":1232,"commit":"f83aa26c6ae76f876332d6d1ae82a4fd479bd660","tests":["tests/test_mst_remote_mcp_1232.py"]},{"checkpoint":1233,"commit":"5b6d1214887507643dfb21ac9636920e5888f88c","tests":["tests/test_mst_remote_mcp_1233.py"]},{"checkpoint":1234,"commit":"7fcfb5f08f26d78d6f023e0f456bc07458e4a146","tests":["tests/test_mst_remote_mcp_1234.py"]},{"checkpoint":1235,"commit":"6a6af677d0f46c717fffa11fa8c17ba2301f10a7","tests":["tests/test_mst_remote_mcp_1235.py"]},{"checkpoint":1236,"commit":"c24b4eb7fbdbb1eafdc3d16e9a198aef0e8ad1d4","tests":["tests/test_mst_remote_mcp_1236.py"]},{"checkpoint":1237,"commit":"0019e3b2d8db12fcc6aeb411f01b832880429a1d","tests":["tests/test_mst_remote_mcp_1237.py"]},{"checkpoint":1238,"commit":"665e54848ff411af471eb364350782060f5588d3","tests":["tests/test_mst_remote_mcp_1238.py"]}],"handoff_receipt":"Four canonical revision-guarded exact readbacks G68: 1gRA-FF4qT_Fqtp_dKvBXY9yv2zw3zBeZOSwuK9Lf5JY@AIABs59VfpErQ9TOZ5BQpsbrqa8UzOVnxER_zsXn7HzpJPVtxKD648tDei_g2MEbjJ6-wQ1GZ1t_L3gZBNSLqrWT3UkOeBzFQxGC5H67dTpg; 1csxFHTtHmLoqoms_785Rj1_jsW5feFSFmEQ0OQSgJf4@AHj4eMQenztq73Aog0FpZSskiRJlaN0gMcAtk5PoWDppwoF0W9mXecbhLbKtZqC-wQoIHH6djgI1Iwp6QTAohiM1ZUw_w1qzqXiR1OKKKzWD; 1LQFptu7Mj1TCvMEhJIOViaJQdhACobi4N05rA9QbX1A@AHj4eMREGmQgsZxhpSnI0GoFlXq7WUXyXmC3tEjuC0pKbTRFFPPAGpyZIbk6wneYPbyalbIcsf_fL6ktX-OnMPSLpb-FPhzqvaGwdBAdg41p; 1d3NnoA3soPqe9OuLFLp8c1NjiUBHIW29J06qkoXn3C0@AHj4eMRhoy_QTh47AxiNImP_2Lmq2qxiG80-h9oIEoOwceAhCG_asImWA60cJv6D2-LOIs7FiTh_lsN1Fsk7GkadPGAfE4QrBXgZPwLIiFwJ. Direct 32 original PR/Main ZIP SHA256/CRC (PR previous turn), 32 embedded DB SHA256/SQLite integrity/branch flags; 4331 PASS each Python, 12 new regressions, exact PR/Main outcome and context arcs63107/62601, coverage91.03738829797284%, all 276 wheel members identical, per-run cross-Python wheel byte equality (cross-run timestamp differs), types new/scope0, mutation9/9, Bandit medium/high/errors0, exact native Main status success.","main_run":47983062750,"merge":"b48b47f4e3d6eb780b60b62abade362e3a8103e8","pr":378,"pr_run":47980907816,"short_scope_reason":null}''')
BASE = "76e69ddae524593cf1dc59cd9ce0e423d57766cb"
HEAD = "a7c6a8490dc68b023c9c350116bc7df2805509fd"
MERGE = "b48b47f4e3d6eb780b60b62abade362e3a8103e8"
BATCH = "MST-508-001"
ROWS = (
    ("f7752d8489ff379187cc76f1b052ce59bb994607", "76e69ddae524593cf1dc59cd9ce0e423d57766cb", "840681ca3886b319188b2d184f253161197970c0",
     "MST §1229: Bind sanitized DNSE discovery observation to observed native identity"),
    ("5e013246c71194a0e8ff9da552a0517fcb7f2593", "f7752d8489ff379187cc76f1b052ce59bb994607", "20bce7175f28a4f6d2dd2da80d2135677437d5c5",
     "MST §1230: Extend offline provider pin for observed DNSE resource; preserve exact URL boundaries"),
    ("c0c3616cbeb14fc371581822dc6cc841828e5308", "5e013246c71194a0e8ff9da552a0517fcb7f2593", "161eb0432d5455f66c030f7403f352d5e7fdf9d4",
     "MST §1231: Allow DNSE offline DCR policy under exact same-host capability checks"),
    ("f83aa26c6ae76f876332d6d1ae82a4fd479bd660", "c0c3616cbeb14fc371581822dc6cc841828e5308", "b0f180aefb7d9df7ef1f0dbc26cf9aea0282e521",
     "MST §1232: Bind explicit DNSE refresh grant to advertised capability and registration echo"),
    ("5b6d1214887507643dfb21ac9636920e5888f88c", "f83aa26c6ae76f876332d6d1ae82a4fd479bd660", "bf8d426c55fa9e020a41d530d59022d84dbb589f",
     "MST §1233: Match fresh raw DNSE resource and issuer metadata to observed capability set"),
    ("7fcfb5f08f26d78d6f023e0f456bc07458e4a146", "5b6d1214887507643dfb21ac9636920e5888f88c", "cbb6329314c65fe87b827df72de73b618826f1a4",
     "MST §1234: Bind DNSE registration to qualified metadata and explicit HTTPS callback"),
    ("6a6af677d0f46c717fffa11fa8c17ba2301f10a7", "7fcfb5f08f26d78d6f023e0f456bc07458e4a146", "1b59587329fc1ded711b75ab114a12a09f8928c7",
     "MST §1235: Bind DNSE registration response to explicit token scopes and registered refresh choice"),
    ("c24b4eb7fbdbb1eafdc3d16e9a198aef0e8ad1d4", "6a6af677d0f46c717fffa11fa8c17ba2301f10a7", "a8391c2c03efa8677c64b8f0db28cc28cb625edd",
     "MST §1236: Prepare expiring DNSE authorization intent with exact resource and reviewed scope binding"),
    ("0019e3b2d8db12fcc6aeb411f01b832880429a1d", "c24b4eb7fbdbb1eafdc3d16e9a198aef0e8ad1d4", "937a67f92030d11ea2bae0ed145a8d2b6489550d",
     "MST §1237: Enforce one-use DNSE callback-to-code-exchange and token response binding"),
    ("665e54848ff411af471eb364350782060f5588d3", "0019e3b2d8db12fcc6aeb411f01b832880429a1d", "36f4c5519f66325eb3db131bcca749340f9618b0",
     "MST §1238: Bind DNSE refresh rotation to observed capability and exact provider lease"),
    ("a7c6a8490dc68b023c9c350116bc7df2805509fd", "665e54848ff411af471eb364350782060f5588d3", "5d4a392bcda872cd1995859af57fcd844488c4f6",
     "G68 repair: preserve §1209 no-dispatch regression with offline DNSE pin"),
)


def fixture():
    data = {"/commits/" + BASE: {"commit": {"tree": {"sha": "023948a9d9f4e8ebaf9b6a948a4938e56feba80d"}}}}
    for commit, parent, tree, title in ROWS:
        data["/commits/" + commit] = {"sha": commit, "parents": [{"sha": parent}],
            "commit": {"tree": {"sha": tree}, "message": title}}
    return data


class G68HistoricalReconciliationTests(unittest.TestCase):
    def chain(self, data, record=None, batch=BATCH, base=BASE, head=HEAD):
        if record is None:
            record = copy.deepcopy(RECORD)
        verify_group_chain(data.__getitem__, record["checkpoints"], base, head,
                           batch_id=batch, record=record)

    def test_original_receipt_and_eleven_commit_chain(self):
        self.assertTrue(g68_record_matches(RECORD))
        validate_g68_receipt_comment(214, BATCH, 7506557848, RECORD)
        self.assertEqual(len(RECORD["checkpoints"]), 10)
        self.chain(fixture())

    def test_copied_receipt_or_wrong_context_denied(self):
        for issue, batch, comment in ((215, BATCH, 7506557848),
                                      (214, "other", 7506557848),
                                      (214, BATCH, 7506557849)):
            with self.assertRaisesRegex(ValueError, "CEP002_G68_RECEIPT_IDENTITY"):
                validate_g68_receipt_comment(issue, batch, comment, RECORD)
        for kwargs in ({"batch": "other"}, {"base": "b"*40},
                       {"head": ROWS[-2][0]}, {"head": "c"*40}):
            with self.assertRaisesRegex(ValueError, "CEP002_G68_RECEIPT_IDENTITY"):
                self.chain(fixture(), **kwargs)

    def test_any_receipt_field_drift_denied(self):
        for name, value in (("pr", 379), ("pr_run", 1), ("main_run", 2),
                            ("merge", "a"*40), ("handoff_receipt", "changed"),
                            ("short_scope_reason", "changed")):
            record = dict(RECORD, **{name: value})
            with self.assertRaisesRegex(ValueError, "CEP002_G68_RECEIPT_IDENTITY"):
                validate_g68_receipt_comment(214, BATCH, 7506557848, record)
        for name in ("tests", "commit", "checkpoint"):
            record = copy.deepcopy(RECORD)
            record["checkpoints"][0][name] = "changed"
            with self.assertRaisesRegex(ValueError, "CEP002_G68_RECEIPT_IDENTITY"):
                self.chain(fixture(), record)
        record = copy.deepcopy(RECORD)
        record["checkpoints"].append({"checkpoint": 1239, "commit": HEAD,
                                      "tests": ["tests/test_mst_remote_mcp_1209.py"]})
        with self.assertRaisesRegex(ValueError, "CEP002_G68_RECEIPT_IDENTITY"):
            self.chain(fixture(), record)

    def test_checkpoint_and_repair_mutations_denied(self):
        for idx, error in ((4, "CEP002_GROUP_COMMIT_CHAIN"), (10, "CEP002_G68_REPAIR_CHAIN")):
            for field in ("title", "parent", "tree", "sha"):
                data = fixture()
                row = data["/commits/" + ROWS[idx][0]]
                if field == "title":
                    row["commit"]["message"] += " changed"
                elif field == "parent":
                    row["parents"] = [{"sha": "a"*40}]
                elif field == "tree":
                    row["commit"]["tree"]["sha"] = "a"*40
                else:
                    row["sha"] = "a"*40
                with self.assertRaisesRegex(ValueError, error):
                    self.chain(data)
        data = fixture()
        data["/commits/" + BASE]["commit"]["tree"]["sha"] = "a"*40
        with self.assertRaisesRegex(ValueError, "CEP002_G68_BASE_TREE"):
            self.chain(data)
        data = fixture()
        del data["/commits/" + HEAD]
        with self.assertRaises(KeyError):
            self.chain(data)

    def test_ordinary_groups_still_require_exact_subject_and_head(self):
        data = fixture()
        with self.assertRaisesRegex(ValueError, "CEP002_GROUP_COMMIT_CHAIN"):
            verify_group_chain(data.__getitem__, RECORD["checkpoints"], BASE, HEAD)
        for i, (commit, _, _, _) in enumerate(ROWS[:-1], 1229):
            data["/commits/" + commit]["commit"]["message"] = f"§{i} canonical"
        with self.assertRaisesRegex(ValueError, "CEP002_GROUP_HEAD"):
            verify_group_chain(data.__getitem__, RECORD["checkpoints"], BASE, HEAD)
        verify_group_chain(data.__getitem__, RECORD["checkpoints"], BASE, ROWS[-2][0])

    def test_historical_repair_does_not_bypass_ci_or_earn_credit(self):
        data = fixture()
        anchor = "f"*40
        data["/compare/" + anchor + "..." + BASE] = {
            "status":"ahead", "merge_base_commit":{"sha":anchor}}
        data["/pulls/378"] = {"number":378, "merged":True, "merge_commit_sha":MERGE,
            "base":{"sha":BASE,"ref":"main"}, "head":{"sha":HEAD}}
        data["/commits/" + MERGE] = {"sha":MERGE,"parents":[{"sha":BASE}],
            "commit":{"tree":{"sha":ROWS[-1][2]}}}
        data["/branches/main"] = {"commit":{"sha":MERGE}}
        data["/pulls?state=open&per_page=100&page=1"] = []
        state = {"batch_id":BATCH,"start":1229,"target":10,"anchor":anchor,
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
