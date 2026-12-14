import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, new_session
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW


class AuthorizationEntropyQualificationTests(unittest.TestCase):
    def test_bad_client_never_requests_entropy(self):
        self.assertEqual(new_session(fixture_client(), NOW).created_at, NOW)
        client = fixture_client()
        object.__delattr__(client, "client_id")
        with patch("scripts.mst_remote_mcp_oauth1169.secrets.token_urlsafe") as entropy:
            for bad in (None, client):
                with self.assertRaisesRegex(OAuthDenied, "CLIENT_REQUIRED"):
                    new_session(bad, NOW)
            entropy.assert_not_called()
