import unittest
from dataclasses import replace
from scripts.mst_ci_admission import (
    REPO, WORKFLOW, WORKFLOW_BLOB, CheckpointCommit, Run, official_branch,
    push_excluded, validate_batch, cancellation_candidate,
)

def sh(n): return f"{n:040x}"

class AdmissionTests(unittest.TestCase):
    def test_existing_numeric_route(self):
        self.assertEqual(official_branch("MST-508-001",1169,1178),"batch-native/mst-508-001-1169-1178")
        self.assertTrue(push_excluded(official_branch("MST-508-001",1169,1178)))
        for x in ("main","batch-native/mst-mcp-token-1179-1188-staging",
                  "batch-native/mst-508-001-1169-1178-staging","engineering/foo"):
            self.assertFalse(push_excluded(x))
        for x in ("MST-abc","MFX-508-001"):
            with self.assertRaises(ValueError): official_branch(x,1,10)

    def chain(self):
        return tuple(CheckpointCommit(1209+i,sh(i+2),sh(i+1),sh(i+20),
                    f"§{1209+i} implementation",(f"tests/test_{i}.py",)) for i in range(10))

    def test_batch_complete_chain(self):
        c=self.chain()
        self.assertEqual(validate_batch(sh(1),sh(19),1209,1218,c),sh(11))
        for bad in (replace(c[0],subject="MST §1209: wrong"),replace(c[0],tests=()),
                    replace(c[0],subject="§1209 implementation\nsecond line"),
                    replace(c[0],tree=sh(19)),replace(c[0],parent=sh(99))):
            with self.assertRaises(ValueError):
                validate_batch(sh(1),sh(19),1209,1218,(bad,)+c[1:])
        with self.assertRaises(ValueError):
            validate_batch(sh(1),sh(19),1209,1213,c[:5])

    def test_advisory_protects_exact_evidence(self):
        run=Run(1,1,REPO,WORKFLOW,WORKFLOW_BLOB,"push","batch-native/mst-example",sh(2),"queued")
        pr=replace(run,run_id=2,event="pull_request")
        kw=dict(current_branch_head=sh(2),exact_pr=pr,protected_ids=frozenset((2,)),inventory_complete=True)
        self.assertEqual(cancellation_candidate(run,**kw),"REVIEW_DUPLICATE_PUSH")
        self.assertEqual(cancellation_candidate(run,**dict(kw,inventory_complete=False)),"KEEP")
        self.assertEqual(cancellation_candidate(run,**dict(kw,protected_ids=frozenset((1,2)))),"KEEP")
        for bad in (replace(run,branch="main"),replace(run,event="pull_request"),
                    replace(run,repo="ngluonghoa/MFX"),replace(run,workflow_blob=sh(3)),
                    replace(run,status="completed"),replace(run,branch="engineering/x")):
            self.assertEqual(cancellation_candidate(bad,**kw),"KEEP")
        for badpr in (replace(pr,head=sh(3)),replace(pr,branch="batch-native/other"),
                      replace(pr,workflow_blob=sh(3)),replace(pr,status="completed")):
            self.assertEqual(cancellation_candidate(run,**dict(kw,exact_pr=badpr)),"KEEP")

    def test_superseded_requires_live_proof(self):
        run=Run(1,1,REPO,WORKFLOW,WORKFLOW_BLOB,"push","batch-native/mst-example",sh(2),"in_progress")
        kw=dict(current_branch_head=sh(3),inventory_complete=True)
        self.assertEqual(cancellation_candidate(run,**kw),"KEEP")
        self.assertEqual(cancellation_candidate(run,**kw,superseded=True),"REVIEW_SUPERSEDED_PUSH")
        self.assertEqual(cancellation_candidate(run,**dict(kw,current_branch_head=None),superseded=True),"KEEP")
