import unittest
from dataclasses import replace
from datetime import timedelta
from unittest.mock import patch
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import lease

class ObservedInitializeTests(unittest.TestCase):
    def test_exact_resource_no_dispatch_or_expired_lease(self):
        v=lease()
        d=lease("DNSE",True)
        with patch("http.client.HTTPSConnection") as net:
            p=observed_initialize(v,1,NOW)
            self.assertEqual(p.request.resource,"https://ai.vcbs.com.vn/api/mcp")
            self.assertEqual(observed_initialize(d,1,NOW).request.resource,"https://mcp.dnse.com.vn/mcp")
            net.assert_not_called()
        with self.assertRaises(ObservedDenied):
            observed_initialize(replace(v,policy=d.policy),1,NOW)
        with self.assertRaises(ValueError):
            observed_initialize(v,1,NOW+timedelta(seconds=120))
