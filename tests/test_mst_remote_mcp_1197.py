import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, LegacySession, LegacyCapabilities, ArgumentRule, prepare_read_call, decode_message
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1195 import reviewed_fixture
from test_mst_remote_mcp_1173 import NOW

class ReadCallTests(unittest.TestCase):
    def test_intent_no_network(self):
        l=fixture_lease();r,i=reviewed_fixture()
        s=LegacySession(LegacyCapabilities("2025-11-25",True,False))
        a=prepare_read_call(l,s,r,i,(ArgumentRule("symbol","string",("FPT",)),),{"symbol":"FPT"},3,NOW)
        self.assertEqual(a.resource,l.policy.client.resource)
        self.assertEqual(decode_message(a.body)["method"],"tools/call")
        self.assertNotIn("fake-access",repr(a))
        with self.assertRaises(RuntimeDenied):prepare_read_call(l,LegacySession(LegacyCapabilities("2025-11-25",True,True)),r,i,(),{},3,NOW)

