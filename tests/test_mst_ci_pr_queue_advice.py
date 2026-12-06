"""CI cross-alignment regressions, without network or cancellation authority."""
import unittest
from dataclasses import replace
from scripts.mst_ci_admission import (
    REPO, WORKFLOW_BLOB, PRIdentity, PRRun, staging_advice, queue_advice,
)


class PRQueueAdviceTests(unittest.TestCase):
    def setUp(self):
        self.pr = PRIdentity(REPO,365,7,WORKFLOW_BLOB,"a"*40,"b"*40,"c"*40)
        self.run_now = PRRun(REPO,365,7,WORKFLOW_BLOB,100,1,"pull_request",
                             "a"*40,"b"*40,"c"*40,"queued")

    def reasons(self,*runs,**kwargs):
        kwargs.setdefault("inventory_complete",True)
        rows = queue_advice(self.pr,runs,**kwargs)
        self.assertTrue(all(r["cancel_authorized"] is False for r in rows))
        return [r["advice"] for r in rows]

    def test_complete_group_publication(self):
        for n in (10,25):
            self.assertEqual(staging_advice(n,eligible_scope_complete=True),"PUBLISH_GROUP_ONCE")
            self.assertEqual(staging_advice(n,eligible_scope_complete=False),"STAGE_WITHOUT_PR")

    def test_short_scope_and_invalid_group(self):
        self.assertEqual(staging_advice(3,eligible_scope_complete=True),"STAGE_WITHOUT_PR")
        self.assertEqual(staging_advice(3,eligible_scope_complete=True,short_scope_reason="finite"),"PUBLISH_GROUP_ONCE")
        self.assertEqual(staging_advice(0,eligible_scope_complete=True,short_scope_reason="finite"),"STAGE_WITHOUT_PR")
        for n in (-1,True,"10"):
            with self.assertRaises(ValueError): staging_advice(n,eligible_scope_complete=True)
        with self.assertRaises(ValueError): staging_advice(3,eligible_scope_complete=True,short_scope_reason=" ")

    def test_exact_current_and_required_protection(self):
        self.assertEqual(self.reasons(self.run_now),["PROTECT_CURRENT_EXACT"])
        self.assertEqual(self.reasons(self.run_now,protected_ids=frozenset({100})),["PROTECT_REQUIRED_OR_PINNED"])

    def test_exact_duplicate_review_only(self):
        self.assertEqual(self.reasons(self.run_now,replace(self.run_now,run_id=101)),
                         ["REVIEW_EXACT_DUPLICATES_KEEP_REQUIRED_CHECKS"]*2)
        self.assertEqual(self.reasons(self.run_now,replace(self.run_now,run_id=101),protected_ids=frozenset({100})),
                         ["PROTECT_REQUIRED_OR_PINNED","REVIEW_EXACT_DUPLICATES_KEEP_REQUIRED_CHECKS"])

    def test_stale_requires_exact_active_replacement(self):
        old=replace(self.run_now,run_id=99,head="d"*40,tested_sha="e"*40)
        self.assertEqual(self.reasons(old),["PROTECT_UNVERIFIED_OR_BASE_CHANGED"])
        self.assertEqual(self.reasons(old,self.run_now),["REVIEW_SUPERSEDED_HEAD","PROTECT_CURRENT_EXACT"])
        self.assertEqual(self.reasons(old,replace(self.run_now,status="completed")),
                         ["PROTECT_UNVERIFIED_OR_BASE_CHANGED","PRESERVE_HISTORICAL_EVIDENCE"])

    def test_changed_base_or_tested_identity_protected(self):
        for old in (replace(self.run_now,run_id=99,head="d"*40,base="e"*40),
                    replace(self.run_now,run_id=99,tested_sha="d"*40)):
            self.assertEqual(self.reasons(old,self.run_now),["PROTECT_UNVERIFIED_OR_BASE_CHANGED","PROTECT_CURRENT_EXACT"])

    def test_other_scope_and_invalid_identity(self):
        for changes in ({"number":364},{"workflow_id":8},{"workflow_blob":"d"*40},
                        {"repo":"ngluonghoa/MFX"},{"event":"push"},{"event":"issue_comment"},
                        {"event":"schedule"},{"head":""},{"attempt":True},{"status":None}):
            self.assertEqual(self.reasons(replace(self.run_now,**changes)),["PROTECT_OTHER_OR_UNVERIFIED"])

    def test_completed_and_unknown_status_preserved(self):
        self.assertEqual(self.reasons(replace(self.run_now,status="completed")),["PRESERVE_HISTORICAL_EVIDENCE"])
        self.assertEqual(self.reasons(replace(self.run_now,status="unknown")),["PROTECT_UNVERIFIED_INVENTORY"])

    def test_incomplete_inventory_protected(self):
        self.assertEqual(self.reasons(self.run_now,replace(self.run_now,run_id=101),inventory_complete=False),
                         ["PROTECT_UNVERIFIED_INVENTORY"]*2)
        self.assertEqual(queue_advice(self.pr,(self.run_now,))[0]["advice"],"PROTECT_UNVERIFIED_INVENTORY")

    def test_conflicting_inventory_rejected(self):
        with self.assertRaises(ValueError): queue_advice(replace(self.pr,tested_sha=""),(self.run_now,))
        with self.assertRaises(ValueError): self.reasons(self.run_now,replace(self.run_now,status="in_progress"))
        with self.assertRaises(ValueError): self.reasons(self.run_now,replace(self.run_now,attempt=2,base="d"*40))

    def test_attempts_not_distinct_duplicates(self):
        self.assertEqual(self.reasons(self.run_now,replace(self.run_now,attempt=2)),
                         ["PROTECT_CURRENT_EXACT"]*2)
