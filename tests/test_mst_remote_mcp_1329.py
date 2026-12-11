import unittest
from datetime import timedelta
from urllib.parse import urlencode

from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, new_session, authorization_url, validate_callback
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class AuthorizationSessionConsumptionTests(unittest.TestCase):
    def test_mutated_session_ttl_or_state_cannot_issue_url(self):
        for attr, bad in (("expires_at", NOW + timedelta(days=1)), ("state", "invalid")):
            session = new_session(fixture_client(), NOW)
            object.__setattr__(session, attr, bad)
            with self.assertRaises(OAuthDenied):
                authorization_url(session, NOW)

    def test_mutated_client_endpoint_and_callback_denied(self):
        session = new_session(fixture_client(), NOW)
        object.__setattr__(session.client, "authorization_endpoint", "https://example.invalid/authorize")
        with self.assertRaises(OAuthDenied):
            authorization_url(session, NOW)
        uri = session.client.redirect_uri + "?" + urlencode({"state": session.state,
                  "iss": session.client.issuer, "code": "fixture"})
        with self.assertRaises(OAuthDenied):
            validate_callback(session, uri, NOW)
        good = new_session(fixture_client(), NOW)
        self.assertTrue(authorization_url(good, NOW).startswith(good.client.authorization_endpoint))
