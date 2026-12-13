import unittest
from scripts.mst_remote_mcp_binding1294 import wire_snapshot, BindingDenied
from scripts.mst_remote_mcp_http1219 import WireRequest

class DirectWireHeaderValueTests(unittest.TestCase):
    def test_header_value_bounds_and_control_rejection(self):
        for value in ("one\r\ntwo", "x\x00", "é", "x" * 4097):
            with self.assertRaisesRegex(BindingDenied, "BINDING_WIRE_HEADERS_DENIED"):
                wire_snapshot(WireRequest("https://fixture.invalid", b"{}", (("X-Test", value),)))
        self.assertEqual(wire_snapshot(WireRequest("https://fixture.invalid", b"{}", (("X-Test", "a b"),)))[2],
                         (("X-Test", "a b"),))
