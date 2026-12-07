import unittest

from datetime import timedelta
from dataclasses import replace
from scripts.mst_remote_mcp_token1179 import TokenDenied, bearer_value
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW

class BearerTargetTests(unittest.TestCase):
    def test_exact_resource_and_margin(self):
        l=fixture_lease()
        c=l.policy.client
        self.assertEqual(bearer_value(l,c,c.resource,NOW),"Bearer fake-access")
        for target in (c.resource+"/",c.resource+"?x=1","https://evil.test/mcp"):
            with self.assertRaises(TokenDenied):
                bearer_value(l,c,target,NOW)
        with self.assertRaises(TokenDenied):
            bearer_value(l,replace(c,client_id="other"),c.resource,NOW)
        for t in (NOW-timedelta(seconds=1),l.expires_at-timedelta(seconds=5),l.expires_at):
            with self.assertRaises(TokenDenied):
                bearer_value(l,c,c.resource,t)

