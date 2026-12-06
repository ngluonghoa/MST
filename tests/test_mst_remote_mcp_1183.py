import unittest

from datetime import timedelta
from scripts.mst_remote_mcp_token1179 import TokenPolicy, TokenDenied, validated_expiry, validated_scopes
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW

class TokenLimitsTests(unittest.TestCase):
    def test_exact_limits(self):
        p=TokenPolicy(fixture_client(),"market.read",False)
        self.assertEqual(validated_expiry({"expires_in":60},p,NOW),NOW+timedelta(seconds=60))
        self.assertEqual(validated_scopes({"scope":"market.read"},p),frozenset({"market.read"}))
        for value in (True,0,-1,3601,"60"):
            with self.assertRaises(TokenDenied):
                validated_expiry({"expires_in":value},p,NOW)
        for obj in ({},{"scope":"market.read trade"},{"scope":"other"}):
            with self.assertRaises(TokenDenied):
                validated_scopes(obj,p)

