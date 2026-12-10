import unittest
from dataclasses import replace

from scripts.mst_remote_mcp_oauth1169 import OAuthDenied
from test_mst_remote_mcp_1170 import fixture_client


class PublicClientIdentityTypeTests(unittest.TestCase):
    def test_equal_string_subclasses_are_not_identity_pins(self):
        class Text(str):
            pass
        client = fixture_client()
        for field in ("resource", "client_id", "redirect_uri"):
            with self.assertRaises(OAuthDenied):
                replace(client, **{field: Text(getattr(client, field))})

    def test_exact_public_client_still_valid(self):
        self.assertEqual(replace(fixture_client()), fixture_client())
