import unittest
from scripts.mst_remote_mcp_dnse1229 import DnseCodeGuard, prepare_dnse_authorization
from test_mst_remote_mcp_1235 import token_policy
from test_mst_remote_mcp_1236 import NOW
from test_mst_remote_mcp_1237 import callback, body


class CodeCompletionDisposalTests(unittest.TestCase):
    def test_completion_disposes_owned_authorization(self):
        for valid in (True, False):
            intent = prepare_dnse_authorization(token_policy(), NOW)
            guard = DnseCodeGuard(intent, NOW)
            pending = guard.begin(callback(intent), NOW)
            if valid:
                self.assertEqual(guard.complete(pending, body(), NOW).generation, 0)
            else:
                with self.assertRaises(ValueError):
                    guard.complete(pending, b'{}', NOW)
            self.assertIsNone(guard._intent)
            self.assertIsNone(guard._consumer)
            self.assertIsNone(guard._last_now)
