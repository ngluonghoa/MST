import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import lease,body

class ObservedRefreshTests(unittest.TestCase):
    def test_dnse_rotation_vcbs_hold_and_policy_mismatch(self):
        d=lease("DNSE",True)
        v=lease()
        g=ObservedRefreshGuard(d)
        p=g.begin(NOW)
        self.assertEqual(p.endpoint,"https://mcp.dnse.com.vn/oauth2/token")
        n=g.complete(p,body(True,"new-access","new-refresh"),NOW)
        self.assertEqual(n.lease.generation,1)
        self.assertEqual(n.policy,d.policy)
        for bad in (v,replace(d,policy=v.policy)):
            with self.assertRaises(ObservedDenied):
                ObservedRefreshGuard(bad)
