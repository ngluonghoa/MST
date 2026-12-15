import unittest
from scripts.mst_remote_mcp_dnse1229 import DnseCodeGuard, prepare_dnse_authorization
from test_mst_remote_mcp_1235 import token_policy
from test_mst_remote_mcp_1236 import NOW
from test_mst_remote_mcp_1237 import callback


class CodeAbandonDisposalTests(unittest.TestCase):
    def test_ambiguous_disposes_guard_references(self):
        intent = prepare_dnse_authorization(token_policy(), NOW)
        guard = DnseCodeGuard(intent, NOW)
        guard.abandon_ambiguous(guard.begin(callback(intent), NOW))
        self.assertIsNone(guard._intent)
        self.assertIsNone(guard._consumer)
        with self.assertRaises(ValueError):
            guard.begin(callback(intent), NOW)
