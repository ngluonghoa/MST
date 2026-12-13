import unittest
from scripts.mst_remote_mcp_binding1294 import wire_snapshot, BindingDenied
from scripts.mst_remote_mcp_http1219 import WireRequest

class DirectWireHeaderNameTests(unittest.TestCase):
    def test_header_names_are_bounded_tokens(self):
        for key in ("bad header", "bad:header", "x\n", "x" * 65, "é"):
            with self.assertRaisesRegex(BindingDenied, "BINDING_WIRE_HEADERS_DENIED"):
                wire_snapshot(WireRequest("https://fixture.invalid", b"{}", ((key, "fixture"),)))
        self.assertEqual(wire_snapshot(WireRequest("https://fixture.invalid", b"{}", (("X-Test", "ok"),)))[2],
                         (("X-Test", "ok"),))
