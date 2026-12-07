import unittest

import json
from dataclasses import replace
from datetime import timedelta
from scripts.mst_remote_mcp_token1179 import TokenDenied, prepare_refresh, rotated_lease
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

def rotation_body(**changes):
    data={"access_token":"next-access","refresh_token":"next-refresh","token_type":"Bearer",
          "scope":"market.read","expires_in":60}
    data.update(changes)
    return json.dumps(data).encode()

class RotationTests(unittest.TestCase):
    def test_rotation_and_stale_intent(self):
        l=fixture_lease()
        intent=prepare_refresh(l,NOW)
        n=rotated_lease(l,intent,rotation_body(),NOW+timedelta(seconds=1))
        self.assertEqual(n.generation,1)
        for change in ({"refresh_token":"fake-refresh"},{"access_token":"fake-refresh"},
                       {"refresh_token":"fake-access"},{"scope":"market.read trade"}):
            with self.assertRaises(TokenDenied):
                rotated_lease(l,intent,rotation_body(**change),NOW)
        with self.assertRaises(TokenDenied):
            rotated_lease(l,replace(intent,generation=1),rotation_body(),NOW)
        with self.assertRaises(TokenDenied):
            rotated_lease(n,intent,rotation_body(),NOW+timedelta(seconds=2))

