import unittest
from scripts.mst_remote_mcp_oauth1169 import CallbackConsumer, OAuthDenied
from scripts.mst_remote_mcp_dnse1229 import prepare_dnse_authorization
from test_mst_remote_mcp_1235 import token_policy
from test_mst_remote_mcp_1236 import NOW
from test_mst_remote_mcp_1237 import callback


class CallbackSessionDisposalTests(unittest.TestCase):
    def test_consumed_session_is_not_retained(self):
        intent = prepare_dnse_authorization(token_policy(), NOW)
        guard = CallbackConsumer(intent.session)
        result = guard.consume(callback(intent), NOW)
        self.assertIs(result.session, intent.session)
        self.assertIsNone(guard._session)
        self.assertIsNone(guard._pin)
        with self.assertRaisesRegex(OAuthDenied, "CALLBACK_ALREADY_CONSUMED"):
            guard.consume(callback(intent), NOW)
