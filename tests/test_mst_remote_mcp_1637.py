import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_dnse1229 import DnseCodeGuard, prepare_dnse_authorization, QualificationDenied
from test_mst_remote_mcp_1235 import token_policy
from test_mst_remote_mcp_1236 import NOW
from test_mst_remote_mcp_1237 import callback


class CodePreparationFailureTests(unittest.TestCase):
    def test_consumed_callback_failure_holds_and_disposes(self):
        intent = prepare_dnse_authorization(token_policy(), NOW)
        guard = DnseCodeGuard(intent, NOW)
        with patch("scripts.mst_remote_mcp_dnse1229.scoped_code_exchange", side_effect=ValueError("fixture")):
            with self.assertRaisesRegex(QualificationDenied, "DNSE_EXCHANGE_BINDING_DENIED"):
                guard.begin(callback(intent), NOW)
        self.assertIsNone(guard._intent)
        with self.assertRaisesRegex(QualificationDenied, "DNSE_CODE_GUARD_HOLD"):
            guard.begin(callback(intent), NOW)
