import unittest

from scripts.mst_remote_mcp_oauth1169 import CallbackConsumer, OAuthDenied, new_session
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class CallbackConsumerConstructionTests(unittest.TestCase):
    def test_invalid_retained_session_cannot_create_callback_latch(self):
        session = new_session(fixture_client(), NOW)
        object.__setattr__(session, "state", "bad")
        for invalid in (session, object()):
            with self.assertRaisesRegex(OAuthDenied, "SESSION_INVALID"):
                CallbackConsumer(invalid)
        self.assertIsInstance(CallbackConsumer(new_session(fixture_client(), NOW)),
                              CallbackConsumer)
