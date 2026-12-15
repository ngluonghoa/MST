import unittest
from datetime import timedelta
from scripts.mst_remote_mcp_dnse1229 import DnseCodeGuard, prepare_dnse_authorization, QualificationDenied
from test_mst_remote_mcp_1235 import token_policy
from test_mst_remote_mcp_1236 import NOW
from test_mst_remote_mcp_1237 import callback


class CodeDriftDisposalTests(unittest.TestCase):
    def test_rollback_disposes_owned_authorization(self):
        intent = prepare_dnse_authorization(token_policy(), NOW)
        guard = DnseCodeGuard(intent, NOW + timedelta(seconds=1))
        with self.assertRaisesRegex(QualificationDenied, "DNSE_AUTHORIZATION_DRIFT"):
            guard.begin(callback(intent), NOW)
        self.assertIsNone(guard._intent)
        self.assertIsNone(guard._consumer)
