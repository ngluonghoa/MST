import unittest

from scripts.mst_remote_mcp_token1179 import TokenPolicy, TokenDenied
from test_mst_remote_mcp_1170 import fixture_client

class TokenPolicyTests(unittest.TestCase):
    def test_explicit_policy(self):
        c=fixture_client()
        self.assertEqual(TokenPolicy(c,"market.read",False).requested_scopes,"market.read")
        for scope in ("", "market.read market.read", "market.read  other", "bad\nscope"):
            with self.assertRaises(TokenDenied):
                TokenPolicy(c,scope,False)
        with self.assertRaises(TokenDenied):
            TokenPolicy(c,"market.read",1)

