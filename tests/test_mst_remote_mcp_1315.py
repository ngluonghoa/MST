import unittest

from scripts.mst_remote_mcp_observed1244 import auth_snapshot
from scripts.mst_remote_mcp_session1254 import ObservedRuntime, ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1251 import lease


class TypedAuthorizationPinTests(unittest.TestCase):
    def test_python_boolean_integer_equality_cannot_hide_type_drift(self):
        self.assertNotEqual(auth_snapshot(0), auth_snapshot(False))
        self.assertNotEqual(auth_snapshot(1), auth_snapshot(True))
        v = lease()
        g = ObservedRuntime(v, NOW)
        object.__setattr__(v.lease, "generation", False)
        with self.assertRaises(ObservedRuntimeDenied):
            g.begin_initialize(1, NOW)
        self.assertEqual(g.status()["phase"], "HELD")
