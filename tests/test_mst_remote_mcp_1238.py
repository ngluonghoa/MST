import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_dnse1229 import *
from test_mst_remote_mcp_1233 import qualified
from test_mst_remote_mcp_1236 import NOW
from test_mst_remote_mcp_1237 import lease,body
class RefreshBindingTests(unittest.TestCase):
    def test_bound_refresh_and_drift(self):
        q=qualified()
        l=lease()
        g=dnse_refresh_guard(q,l)
        p=g.begin(NOW)
        self.assertEqual(g.complete(p,body("new-access","new-refresh"),NOW).generation,1)
        with self.assertRaises(ValueError):
            dnse_refresh_guard(replace(q,endpoints=replace(q.endpoints,token_endpoint="https://mcp.dnse.com.vn/other")),l)
        g=dnse_refresh_guard(q,l)
        p=g.begin(NOW)
        g.abandon_ambiguous(p)
        with self.assertRaises(ValueError):
            g.begin(NOW)
