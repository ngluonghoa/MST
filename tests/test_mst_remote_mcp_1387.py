import unittest
from dataclasses import replace

from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, new_session
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class AuthorizationConstructorTests(unittest.TestCase):
    def test_mutated_client_and_equal_state_alias_are_denied_at_creation(self):
        class StateAlias(str):
            pass

        c = fixture_client()
        object.__setattr__(c, "client_id", "")
        with self.assertRaises(OAuthDenied):
            new_session(c, NOW)
        session = new_session(fixture_client(), NOW)
        with self.assertRaisesRegex(OAuthDenied, "SESSION_STATE_DENIED"):
            replace(session, state=StateAlias(session.state))
        self.assertEqual(session.client.provider, "SSI")
