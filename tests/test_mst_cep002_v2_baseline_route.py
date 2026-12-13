"""Native refresh route uses an exact branch/workflow pair; never self-authorizes."""
import json
import unittest
import test_mst_cep002_baseline_review as previous
from scripts.mst_cep002_baseline_review import (
    BRANCH, WORKFLOW_BLOB, V2_REFRESH_BRANCH, V2_REFRESH_WORKFLOW_BLOB, WORKFLOW,
    G61_REFRESH_BRANCH, G61_REFRESH_WORKFLOW_BLOB,
    G68_REFRESH_BRANCH, G68_REFRESH_WORKFLOW_BLOB,
    G77_REFRESH_BRANCH, G77_REFRESH_WORKFLOW_BLOB,
)


class RefreshRouteTests(unittest.TestCase):
    def setUp(self):
        self.case = previous.BaselineReviewTests()
        self.case.setUp()
        self.get = self.case.get

    def bind(self, branch, blob):
        self.case.run["head_branch"] = branch
        def get(path):
            if path.startswith("/contents/" + WORKFLOW + "?ref="):
                return {"sha": blob}
            return self.get(path)
        self.case.get = get

    def test_exact_old_and_new_routes(self):
        for branch, blob in ((BRANCH, WORKFLOW_BLOB), (V2_REFRESH_BRANCH, V2_REFRESH_WORKFLOW_BLOB),
                             (G61_REFRESH_BRANCH, G61_REFRESH_WORKFLOW_BLOB),
                             (G68_REFRESH_BRANCH, G68_REFRESH_WORKFLOW_BLOB),
                             (G77_REFRESH_BRANCH, G77_REFRESH_WORKFLOW_BLOB)):
            with self.subTest(branch=branch):
                self.bind(branch, blob)
                raw, reviewed = self.case.review()
                self.assertEqual(raw, self.case.raw)
                r = json.loads(reviewed)
                self.assertFalse(r["acceptance_authority"])
                self.assertFalse(r["incremental_baseline_authorized"])

    def test_crossed_route_and_unknown_branch_rejected(self):
        for branch, blob, reason in (
                (BRANCH, V2_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (V2_REFRESH_BRANCH, WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (G61_REFRESH_BRANCH, V2_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (V2_REFRESH_BRANCH, G61_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (BRANCH, G61_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (G61_REFRESH_BRANCH, WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (G68_REFRESH_BRANCH, G61_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (G61_REFRESH_BRANCH, G68_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (G68_REFRESH_BRANCH, WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (BRANCH, G68_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (G68_REFRESH_BRANCH, V2_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (V2_REFRESH_BRANCH, G68_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (BRANCH, G77_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (G77_REFRESH_BRANCH, WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (V2_REFRESH_BRANCH, G77_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (G77_REFRESH_BRANCH, V2_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (G61_REFRESH_BRANCH, G77_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (G77_REFRESH_BRANCH, G61_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (G68_REFRESH_BRANCH, G77_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                (G77_REFRESH_BRANCH, G68_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_WORKFLOW"),
                ("engineering/unapproved", G77_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_RUN"),
                ("engineering/unapproved", G68_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_RUN"),
                ("engineering/unapproved", V2_REFRESH_WORKFLOW_BLOB, "BASELINE_NATIVE_RUN")):
            with self.subTest(branch=branch), self.assertRaisesRegex(ValueError, reason):
                self.bind(branch, blob)
                self.case.review()
