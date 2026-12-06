import unittest

from urllib.parse import parse_qs
from dataclasses import replace
from scripts.mst_remote_mcp_token1179 import TokenDenied, prepare_refresh, SecretTokens
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class RefreshIntentTests(unittest.TestCase):
    def test_exact_form(self):
        l=fixture_lease()
        i=prepare_refresh(l,NOW)
        c=l.policy.client
        self.assertEqual(i.endpoint,c.token_endpoint)
        self.assertEqual(i.generation,l.generation)
        self.assertEqual(parse_qs(i.body.decode()),{"grant_type":["refresh_token"],
            "refresh_token":["fake-refresh"],"client_id":[c.client_id],
            "resource":[c.resource],"scope":["market.read"]})
        self.assertNotIn("fake-refresh",repr(i))
        with self.assertRaises(TokenDenied):
            prepare_refresh(replace(l,secrets=SecretTokens("fake-access")),NOW)

