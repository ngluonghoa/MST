import unittest
from scripts.mst_remote_mcp_binding1294 import BindingDenied, wire_snapshot
from scripts.mst_remote_mcp_http1219 import WireRequest


class BindingHeaderAggregateTests(unittest.TestCase):
    def test_aggregate_is_bounded_before_snapshot(self):
        resource = "https://mcp.dnse.com.vn/mcp"
        self.assertEqual(wire_snapshot(WireRequest(resource, b"{}", (("X-A", "ok"),)))[0], resource)
        rows = tuple((f"X-{i}", "a" * 4096) for i in range(17))
        with self.assertRaisesRegex(BindingDenied, "BINDING_WIRE_HEADERS_DENIED"):
            wire_snapshot(WireRequest(resource, b"{}", rows))
