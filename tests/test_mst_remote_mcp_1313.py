import unittest
from scripts.mst_remote_mcp_session1254 import ObservedRuntime, ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import lease
from test_mst_remote_mcp_1255 import init_reply

class RuntimeLeaseBindingTests(unittest.TestCase):
    def test_changed_bearer_on_same_lease_is_denied_before_or_after_begin(self):
        for started in (False, True):
            v = lease()
            g = ObservedRuntime(v, NOW)
            p = g.begin_initialize(1, NOW) if started else None
            object.__setattr__(v.lease.secrets, "access_token", "changed-access")
            with self.assertRaises(ObservedRuntimeDenied):
                if started:
                    g.complete_initialize(p, init_reply(), NOW)
                else:
                    g.begin_initialize(1, NOW)
            self.assertEqual(g.status()["phase"], "HELD")
            self.assertIsNone(g._lease_pin)
