import unittest

from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, callback_parameters, new_session
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class ExactCallbackResponseTests(unittest.TestCase):
    def test_callback_alias_cannot_override_partition(self):
        session = new_session(fixture_client(), NOW)
        origin = session.client.redirect_uri

        class UriAlias(str):
            def partition(self, sep):
                return origin, "?", "code=fixture&state=" + session.state

        with self.assertRaisesRegex(OAuthDenied, "CALLBACK_RESPONSE_DENIED"):
            callback_parameters(session, UriAlias("https://wrong.example/callback"))
        self.assertEqual(callback_parameters(session, origin + "?code=fixture")["code"],
                         "fixture")
