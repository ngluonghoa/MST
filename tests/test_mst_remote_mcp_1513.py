import unittest
from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, validated_scopes
from test_mst_remote_mcp_1170 import fixture_client

class DirectTokenKeyBudgetTests(unittest.TestCase):
    def test_bounded_utf8_keys_before_scope_consumption(self):
        p=TokenPolicy(fixture_client(),"market.read",False)
        self.assertEqual(validated_scopes({"scope":"market.read"},p),frozenset({"market.read"}))
        for key in ("\ud800","a"*65536,"é"*33000):
            with self.assertRaisesRegex(TokenDenied,"TOKEN_RESPONSE_INVALID"):
                validated_scopes({"scope":"market.read",key:None},p)
