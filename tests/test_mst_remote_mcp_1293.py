import unittest
from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from scripts.mst_remote_mcp_runtime1189 import rpc_request
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1259 import reviewed
from test_mst_remote_mcp_1261 import reply

class PendingWireBindingTests(unittest.TestCase):
    def test_mutated_body_or_headers_hold_and_dispose(self):
        for field,value in (("body",rpc_request(3,"tools/call",{"name":"fixture.read","arguments":{"symbol":"OTHER"}})),
                            ("headers",())):
            g,r=reviewed()
            p=g.begin_read(r,{"symbol":"FIXTURE"},NOW)
            object.__setattr__(p,field,value)
            with self.assertRaises(ObservedRuntimeDenied):
                g.complete_read(p,reply(),NOW)
            self.assertEqual(g.status()["phase"],"HELD")
            self.assertIsNone(g._read_wire)
            self.assertIsNone(g._pending)
        g,r=reviewed()
        p=g.begin_read(r,{"symbol":"FIXTURE"},NOW)
        _,receipt=g.complete_read(p,reply(),NOW)
        self.assertIsNone(g._read_wire)
        self.assertFalse(receipt["retention_authorized"])
