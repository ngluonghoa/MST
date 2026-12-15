import unittest
from scripts.mst_remote_mcp_binding1294 import BindingDenied, wire_snapshot
from scripts.mst_remote_mcp_http1219 import WireRequest


class IncompleteWireHandleTests(unittest.TestCase):
    def test_missing_fields_are_fixed_binding_denials(self):
        for missing in ("resource", "body", "headers"):
            req = WireRequest("https://mcp.dnse.com.vn/mcp", b"{}", ())
            object.__delattr__(req, missing)
            with self.assertRaisesRegex(BindingDenied, "BINDING_WIRE_DENIED"):
                wire_snapshot(req)
