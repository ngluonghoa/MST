"""Synthetic per-turn ledger regressions; no live writes."""
import json
import unittest
from unittest.mock import patch
from scripts.mst_cep002_batch import ledger_snapshot, turn_review, verify
from test_mst_cep002_batch import fixture


def comment(kind, payload):
    fence = chr(96)*3
    return {"body": "MST-CEP-002 " + kind + "\n"+fence+"json\n"+json.dumps(payload)+"\n"+fence}


def start(count=4, identity="turn-one", scope=None, ref=None):
    return {"batch_id": "test", "turn_id": identity, "start_completed": count,
            "remaining_scope": scope, "scope_ref": ref}


def end(count, target=10):
    return {"batch_id": "test", "turn_id": "turn-one", "completed_in_turn": count-4,
            "batch_completed": count, "turn_target": target,
            "reason": "synthetic interruption", "next_checkpoint": 508+count,
            "scope_exhausted": False}


def scenario(count, marker=None, tail=()):
    state, data = fixture(count)
    records = state["records"][4:]
    state["records"] = state["records"][:4]
    comments = [comment("TURN START", start() if marker is None else marker)]
    comments.extend(comment("RECEIPT", {"batch_id": "test", "record": r}) for r in records)
    comments.extend(tail)
    fence = chr(96)*3
    data["/issues/214"] = {"state": "open", "comments": len(comments), "updated_at": "fixed",
                           "body": fence+"json\n"+json.dumps(state)+"\n"+fence}
    data["/issues/214/comments?per_page=100&page=1"] = comments
    return data


def result(data, identity="turn-one"):
    legacy = tuple((r["checkpoint"], r["pr"], r["merge"]) for r in fixture(4)[0]["records"])
    with patch("scripts.mst_cep002_batch.TURN_LEGACY_RECEIPTS", {"test": legacy}):
        state, records, turns = ledger_snapshot(data.__getitem__, 214)
    return turn_review(verify(data.__getitem__, state, records), turns, identity)


class TurnGateTests(unittest.TestCase):
    def test_inherited_four_plus_six_is_not_ten_this_turn(self):
        r = result(scenario(10))
        self.assertEqual((r["completed"], r["completed_in_turn"], r["turn_target"]), (10, 6, 10))
        self.assertEqual((r["bcg"], r["turn_gate"], r["pre_end"]), ("PASS", "NOT_MET", "NOT_MET"))

    def test_ten_new_and_more_than_ten_have_no_cap(self):
        for total in (14, 15, 22):
            r = result(scenario(total))
            self.assertEqual(r["completed_in_turn"], total-4)
            self.assertEqual((r["turn_gate"], r["pre_end"]), ("PASS", "REVIEW_REQUIRED"))
            self.assertFalse(r["may_close_automatically"])

    def test_missing_turn_identity_is_not_pre_end_pass(self):
        r = result(scenario(14), None)
        self.assertEqual((r["bcg"], r["turn_gate"], r["pre_end"]), ("PASS", "UNVERIFIED", "NOT_MET"))

    def test_short_scope_does_not_lower_batch_gate(self):
        r = result(scenario(7, start(scope=3, ref="Handoff finite scope")))
        self.assertEqual((r["turn_target"], r["completed_in_turn"]), (3, 3))
        self.assertEqual((r["bcg"], r["turn_gate"], r["pre_end"]),
                         ("NOT_MET", "SHORT_SCOPE_REVIEW_REQUIRED", "NOT_MET"))

    def test_batch_remaining_is_not_scope_remaining(self):
        for marker in (start(scope=6), start(scope=10, ref="remaining"), start(scope=-1, ref="scope")):
            with self.subTest(marker=marker), self.assertRaisesRegex(ValueError, "TURN_SCOPE"):
                result(scenario(10, marker))

    def test_start_count_cannot_relabel_inherited_receipts(self):
        with self.assertRaisesRegex(ValueError, "TURN_START_COUNT"):
            result(scenario(10, start(count=0)))

    def test_end_report_validated_never_closes_batch(self):
        r = result(scenario(9, tail=[comment("TURN END", end(9))]))
        self.assertTrue(r["turn_closed"])
        self.assertEqual(r["end_report"]["completed_in_turn"], 5)
        self.assertEqual(r["pre_end"], "NOT_MET")
        self.assertFalse(r["may_close_automatically"])

    def test_wrong_end_count_or_missing_reason_rejected(self):
        for key, value in (("completed_in_turn", 10), ("batch_completed", 10),
                           ("next_checkpoint", 999), ("turn_target", 5), ("reason", "")):
            e = end(9)
            e[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                result(scenario(9, tail=[comment("TURN END", e)]))

    def test_new_turn_cannot_reuse_or_hide_previous_unreconciled_turn(self):
        for identity in ("turn-one", "turn-two"):
            with self.assertRaises(ValueError):
                result(scenario(9, tail=[comment("TURN START", start(9, identity))]))

    def test_new_turn_baseline_and_reject_old_id(self):
        data = scenario(9, tail=[comment("TURN END", end(9)),
                                  comment("TURN START", start(9, "turn-two"))])
        r = result(data, "turn-two")
        self.assertEqual((r["completed"], r["completed_in_turn"], r["turn_target"]), (9, 0, 10))
        with self.assertRaisesRegex(ValueError, "CURRENT_TURN_REQUIRED"):
            result(data, "turn-one")

    def test_receipt_after_end_requires_new_turn(self):
        data = scenario(9, tail=[comment("TURN END", end(9)),
            comment("RECEIPT", {"batch_id": "test", "record": fixture(10)[0]["records"][-1]})])
        with self.assertRaisesRegex(ValueError, "RECEIPT_WITHOUT_ACTIVE_TURN"):
            result(data)

    def test_existing_open_pr_still_blocks_after_ten_new(self):
        data = scenario(14)
        data["/pulls?state=open&per_page=1"] = [{"number": 8, "draft": True}]
        r = result(data)
        self.assertEqual((r["bcg"], r["turn_gate"], r["pre_end"]), ("PASS", "PASS", "NOT_MET"))

    def test_new_unregistered_receipt_cannot_extend_migration_prefix(self):
        data = scenario(5)
        data["/issues/214/comments?per_page=100&page=1"].pop(0)
        data["/issues/214"]["comments"] -= 1
        with self.assertRaisesRegex(ValueError, "UNREGISTERED_RECEIPT"):
            result(data)

    def test_legacy_prefix_identity_cannot_change(self):
        data = scenario(4)
        issue = data["/issues/214"]
        issue["body"] = issue["body"].replace('"pr": 100', '"pr": 999')
        with self.assertRaisesRegex(ValueError, "UNREGISTERED_RECEIPT"):
            result(data)

    def test_short_scope_after_numeric_bcg_requires_independent_review(self):
        r = result(scenario(10, start(scope=6, ref="Handoff objectively finite scope")))
        self.assertEqual((r["bcg"], r["turn_gate"], r["pre_end"]),
                         ("PASS", "SHORT_SCOPE_REVIEW_REQUIRED", "REVIEW_REQUIRED"))
        self.assertEqual(r["directive"], "REVIEW_SHORT_SCOPE_AND_PRE_END")
        self.assertFalse(r["may_close_automatically"])
