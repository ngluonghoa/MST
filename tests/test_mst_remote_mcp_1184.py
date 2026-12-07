import unittest

import json
from dataclasses import replace
from scripts.mst_remote_mcp_oauth1169 import CallbackCode, new_session
from scripts.mst_remote_mcp_token1179 import TokenDenied, TokenPolicy, initial_lease
from test_mst_remote_mcp_1170 import fixture_client
from test_mst_remote_mcp_1173 import NOW

def fixture_lease():
    p=TokenPolicy(fixture_client(),"market.read",True)
    s=new_session(p.client,NOW)
    body=json.dumps({"access_token":"fake-access","refresh_token":"fake-refresh",
                     "token_type":"Bearer","scope":"market.read","expires_in":60}).encode()
    return initial_lease(p,CallbackCode(s,"fake-code"),body,NOW)

class TokenLeaseTests(unittest.TestCase):
    def test_initial_and_redaction(self):
        lease=fixture_lease()
        self.assertEqual(lease.generation,0)
        self.assertNotIn("fake-",repr(lease))
        self.assertEqual(lease.scopes,frozenset({"market.read"}))
        for changes in ({"generation":True},{"generation":-1},{"expires_at":NOW},
                        {"scopes":frozenset({"trade"})}):
            with self.assertRaises(TokenDenied):
                replace(lease,**changes)

