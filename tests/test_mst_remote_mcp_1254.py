import unittest
from datetime import timedelta
from unittest.mock import patch
from scripts.mst_remote_mcp_session1254 import ObservedRuntime, ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import lease

class ObservedRuntimeInitializeIntentTests(unittest.TestCase):
    def test_provider_and_single_pending(self):
        for name, refresh in (("DNSE",True),("VCBS",False)):
            v=lease(name,refresh)
            with patch("http.client.HTTPSConnection") as net:
                g=ObservedRuntime(v,NOW)
                p=g.begin_initialize(1,NOW)
                self.assertIs(p.lease,v.lease)
                self.assertEqual(p.request.resource,v.lease.policy.client.resource)
                with self.assertRaises(ObservedRuntimeDenied):
                    g.begin_initialize(2,NOW)
                net.assert_not_called()

    def test_expired_lease_denied(self):
        v=lease()
        with self.assertRaises(ObservedRuntimeDenied):
            ObservedRuntime(v,NOW+timedelta(seconds=120))
