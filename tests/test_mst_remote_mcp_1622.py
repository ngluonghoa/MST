import unittest
from scripts.mst_remote_mcp_binding1294 import BindingDenied, read_wire_snapshot
from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent


class IncompleteReadIntentTests(unittest.TestCase):
    def test_missing_intent_fields_cannot_escape_fixed_denial(self):
        for missing in ("provider", "resource", "request_id", "body", "headers"):
            intent = ReadCallIntent("DNSE", "https://mcp.dnse.com.vn/mcp", 1, b"{}", ())
            self.assertEqual(read_wire_snapshot(intent)[:2], ("DNSE", 1))
            object.__delattr__(intent, missing)
            with self.assertRaisesRegex(BindingDenied, "BINDING_READ_WIRE_DENIED"):
                read_wire_snapshot(intent)
