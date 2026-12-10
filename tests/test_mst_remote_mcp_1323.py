import unittest

from scripts.mst_remote_mcp_session1254 import ObservedRuntimeDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1259 import reviewed
from test_mst_remote_mcp_1261 import reply


class RuntimeReadWireTypeTests(unittest.TestCase):
    def test_equal_mutable_bytes_cannot_replace_issued_read_wire(self):
        g, r = reviewed()
        p = g.begin_read(r, {"symbol": "FIXTURE"}, NOW)
        object.__setattr__(p, "body", bytearray(p.body))
        with self.assertRaises(ObservedRuntimeDenied):
            g.complete_read(p, reply(), NOW)
        self.assertEqual(g.status()["phase"], "HELD")
        self.assertIsNone(g._read_wire)

    def test_exact_immutable_read_wire_remains_accepted_offline(self):
        g, r = reviewed()
        p = g.begin_read(r, {"symbol": "FIXTURE"}, NOW)
        data, receipt = g.complete_read(p, reply(), NOW)
        self.assertEqual(data, {"fixture": 1})
        self.assertIs(receipt["transport_verified"], False)
        self.assertIs(receipt["retention_authorized"], False)
