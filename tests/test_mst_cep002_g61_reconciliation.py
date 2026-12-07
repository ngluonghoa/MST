"""Regression against exact, read-back historical G61 evidence; offline only."""
import copy
import json
import unittest
from unittest.mock import patch

from scripts.mst_cep002_batch import (
    g61_record_matches, validate_g61_receipt_comment, verify_group_chain, verify,
)

RECORD = json.loads(r'''{"checkpoints":[{"checkpoint":1159,"commit":"faa2c2167bd5fd75d497cedabf630d0fab78ece3","tests":["tests/test_mst_remote_mcp_1159.py"]},{"checkpoint":1160,"commit":"1ffea156229b94b0f1c45b43b21f2be977153d7a","tests":["tests/test_mst_remote_mcp_1160.py"]},{"checkpoint":1161,"commit":"92a13662a5a77a5402a3989d5d0b249c1bf77278","tests":["tests/test_mst_remote_mcp_1161.py"]},{"checkpoint":1162,"commit":"a91bec3cb8f6b4dfbe5702ac50323bd284a47343","tests":["tests/test_mst_remote_mcp_1162.py"]},{"checkpoint":1163,"commit":"97ce41f923963c2830da94af88e8993ca31415bd","tests":["tests/test_mst_remote_mcp_1163.py"]},{"checkpoint":1164,"commit":"e2fe607459e4272409a2ab65b763bd0c8e6ebfab","tests":["tests/test_mst_remote_mcp_1164.py"]},{"checkpoint":1165,"commit":"35ee88be9355923f4d8c5985374871cdd1296c76","tests":["tests/test_mst_remote_mcp_1165.py"]},{"checkpoint":1166,"commit":"1d61fecd8586a157a43486bb80211ef37a3d3c6b","tests":["tests/test_mst_remote_mcp_1166.py"]},{"checkpoint":1167,"commit":"508b6f94c823ee0154b473b9cf171834251a8989","tests":["tests/test_mst_remote_mcp_1167.py"]},{"checkpoint":1168,"commit":"c511c8bbf143615b652b1e14b60689cc04454158","tests":["tests/test_mst_remote_mcp_1168.py"]}],"handoff_receipt":"Four canonical revision-guarded exact readbacks G61: 1gRA-FF4qT_Fqtp_dKvBXY9yv2zw3zBeZOSwuK9Lf5JY@AHj4eMTbyud5FQ1gzoHRCwBb8LubozBzxJO4CIUtV1pIJEc33ZMx3zZVsSxbwK6rLjwBYs5u78xZhOAUSbftzPw5DYQnnjr_Vb3CBpevofZR; 1csxFHTtHmLoqoms_785Rj1_jsW5feFSFmEQ0OQSgJf4@AHj4eMRWs83Riak5vYfFjqWqaZcZ2jag4DHsho_15UuV5F326EJyN-pNmrAlyYvtVPcpikI2BnzGyKJpMqQgDR1ODIEUH8H7L2M2dSygtThg; 1LQFptu7Mj1TCvMEhJIOViaJQdhACobi4N05rA9QbX1A@AIABs58mL96hDPwPIpsXyeSHXlMrcPMduiprnhN3ZD5D-ilfmJ4Pxk-oMdmEtwAK9uDKBCfZHbawrmqyNBneVMagrWQuUxDPiPAyRLMoU03U; 1d3NnoA3soPqe9OuLFLp8c1NjiUBHIW29J06qkoXn3C0@AHj4eMRzVjTK6thG2vrD8w8LhsCKZHcgdmfYf3W6rO0CrkhjPzBKwAdAvGJ-chv8apEiatnUAjxP5xC1ot1Dm8H-ZenX5_DVHPuOMnOVqZWI; exact PR/Main attempt1 success, 4208 PASS each Python, 16 ZIP CRC, 32 coverage DB integrity/hash, exact outcomes/arc parity, native status success; 651\u2192661. Discovery engineering only; no live OAuth/data authority.","main_run":47663824100,"merge":"a91222b116041c775e381cd19b0a1b376fe17df5","pr":363,"pr_run":47661032661,"short_scope_reason":null}''')
BASE = "ffbef8324830aeb4eda5509dd82fa3a235d71f61"
HEAD = "c511c8bbf143615b652b1e14b60689cc04454158"
MERGE = "a91222b116041c775e381cd19b0a1b376fe17df5"
BATCH = "MST-508-001"
ROWS = (
    ("faa2c2167bd5fd75d497cedabf630d0fab78ece3", "ffbef8324830aeb4eda5509dd82fa3a235d71f61", "3a4d68897fd19b0a353434566c33460f67ad98a6",
     "MST §1159: pin documented remote provider endpoints"),
    ("1ffea156229b94b0f1c45b43b21f2be977153d7a", "faa2c2167bd5fd75d497cedabf630d0fab78ece3", "be659484555bbabcef54b8aa34ea6e8fd70a51a4",
     "MST §1160: enforce provider-scoped HTTPS discovery URLs"),
    ("92a13662a5a77a5402a3989d5d0b249c1bf77278", "1ffea156229b94b0f1c45b43b21f2be977153d7a", "c95ad602b7d664b548deac09556f8da67a699ed9",
     "MST §1161: derive RFC9728 protected resource metadata candidates"),
    ("a91bec3cb8f6b4dfbe5702ac50323bd284a47343", "92a13662a5a77a5402a3989d5d0b249c1bf77278", "a049973e6aa236a0f49f829adc9c6ae768613815",
     "MST §1162: reject ambiguous or oversized discovery JSON"),
    ("97ce41f923963c2830da94af88e8993ca31415bd", "a91bec3cb8f6b4dfbe5702ac50323bd284a47343", "bfffb34da5826f5573e8e8aec5e30bc73f2bbc8d",
     "MST §1163: bind protected resource metadata to exact provider identity"),
    ("e2fe607459e4272409a2ab65b763bd0c8e6ebfab", "97ce41f923963c2830da94af88e8993ca31415bd", "dbc4f9d96d126fb381ad2ec24632706f8db7a93d",
     "MST §1164: derive bound OAuth and OIDC issuer discovery locations"),
    ("35ee88be9355923f4d8c5985374871cdd1296c76", "e2fe607459e4272409a2ab65b763bd0c8e6ebfab", "d4727b74da980e80fe15f695469ebe58d36cdd09",
     "MST §1165: validate issuer-bound authorization endpoint metadata"),
    ("1d61fecd8586a157a43486bb80211ef37a3d3c6b", "35ee88be9355923f4d8c5985374871cdd1296c76", "0770e1781c3ca1f8132af2c4d8ad7259175853c4",
     "MST §1166: classify explicitly advertised PKCE registration and refresh capability"),
    ("508b6f94c823ee0154b473b9cf171834251a8989", "1d61fecd8586a157a43486bb80211ef37a3d3c6b", "fb3a307c5349468a7af3de7b24b5e87d282e671f",
     "MST §1167: add bounded no-redirect metadata-only HTTPS transport"),
    ("c511c8bbf143615b652b1e14b60689cc04454158", "508b6f94c823ee0154b473b9cf171834251a8989", "1722d3fd083d36dd11bc6c0fc8e98dd3a73cf90f",
     "MST §1168: compose safe per-provider discovery receipt and manual Cloud probe"),
)


def fixture():
    data = {"/commits/" + BASE: {"commit": {"tree": {"sha": "0e073543c332cba350e6356bf77b7ad897ada38a"}}}}
    for commit, parent, tree, title in ROWS:
        data["/commits/" + commit] = {"sha": commit, "parents": [{"sha": parent}],
            "commit": {"tree": {"sha": tree}, "message": title}}
    return data


class G61HistoricalReconciliationTests(unittest.TestCase):
    def chain(self, data, record=None, batch=BATCH, base=BASE, head=HEAD):
        if record is None:
            record = copy.deepcopy(RECORD)
        verify_group_chain(data.__getitem__, record["checkpoints"], base, head,
                           batch_id=batch, record=record)

    def test_original_receipt_and_chain(self):
        self.assertTrue(g61_record_matches(RECORD))
        validate_g61_receipt_comment(214, BATCH, 7459784012, RECORD)
        self.chain(fixture())

    def test_copied_receipt_or_wrong_ledger_denied(self):
        for issue, batch, comment in ((215, BATCH, 7459784012),
                                      (214, "other", 7459784012),
                                      (214, BATCH, 7459784013)):
            with self.assertRaisesRegex(ValueError, "CEP002_G61_RECEIPT_IDENTITY"):
                validate_g61_receipt_comment(issue, batch, comment, RECORD)
        validate_g61_receipt_comment(214, BATCH, None, {"pr": 364})

    def test_any_record_field_drift_denied(self):
        for name, value in (("pr", 364), ("pr_run", 1), ("main_run", 2),
                            ("merge", "a"*40), ("handoff_receipt", "changed"),
                            ("short_scope_reason", "changed")):
            record = dict(RECORD, **{name: value})
            with self.assertRaisesRegex(ValueError, "CEP002_G61_RECEIPT_IDENTITY"):
                validate_g61_receipt_comment(214, BATCH, 7459784012, record)
        record = copy.deepcopy(RECORD)
        record["checkpoints"][0]["tests"] = ["different"]
        with self.assertRaisesRegex(ValueError, "CEP002_G61_RECEIPT_IDENTITY"):
            self.chain(fixture(), record)

    def test_exact_context_and_title_required(self):
        for kwargs in ({"batch": "other"}, {"base": "b"*40}, {"head": "c"*40}):
            with self.assertRaisesRegex(ValueError, "CEP002_G61_RECEIPT_IDENTITY"):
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
            self.chain(data, dict(RECORD, pr=364))
        for i, (commit, _, _, _) in enumerate(ROWS, 1159):
            data["/commits/" + commit]["commit"]["message"] = f"§{i} canonical"
        verify_group_chain(data.__getitem__, RECORD["checkpoints"], BASE, HEAD)

    def test_historical_subject_exception_does_not_bypass_ci(self):
        data = fixture()
        anchor = "f"*40
        data["/compare/" + anchor + "..." + BASE] = {
            "status":"ahead", "merge_base_commit":{"sha":anchor}}
        data["/pulls/363"] = {"number":363, "merged":True, "merge_commit_sha":MERGE,
            "base":{"sha":BASE,"ref":"main"}, "head":{"sha":HEAD}}
        data["/commits/" + MERGE] = {"sha":MERGE,"parents":[{"sha":BASE}],
            "commit":{"tree":{"sha":ROWS[-1][2]}}}
        data["/branches/main"] = {"commit":{"sha":MERGE}}
        data["/pulls?state=open&per_page=100&page=1"] = []
        state = {"batch_id":BATCH,"start":1159,"target":10,"anchor":anchor,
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
