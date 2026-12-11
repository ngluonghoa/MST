import unittest

from scripts.mst_remote_mcp_http1219 import (HttpDenied, ResponseEnvelope, prepare_initialize,
    accept_initialize, prepare_initialized, accept_initialized, prepare_list, accept_list)
from scripts.mst_remote_mcp_runtime1189 import ToolInventory
from test_mst_remote_mcp_1184 import fixture_lease
from test_mst_remote_mcp_1173 import NOW
from test_mst_remote_mcp_1224 import init_reply, bound, ready, listing


class StandaloneHttpWireConsumptionTests(unittest.TestCase):
    def test_initialize_and_notification_reject_equal_mutable_wire(self):
        p = prepare_initialize(fixture_lease(), 1, NOW)
        object.__setattr__(p.request, "body", bytearray(p.request.body))
        with self.assertRaises(HttpDenied):
            accept_initialize(p, init_reply(), NOW)
        s = bound(fixture_lease())
        w = prepare_initialized(s, NOW)
        object.__setattr__(w, "body", bytearray(w.body))
        with self.assertRaises(HttpDenied):
            accept_initialized(s, w, ResponseEnvelope(202, (), b""), NOW)

    def test_list_rejects_equal_mutable_wire_and_forged_sequence_type(self):
        s = ready(fixture_lease())
        p = prepare_list(s, ToolInventory(), 2, NOW)
        object.__setattr__(p.request, "body", bytearray(p.request.body))
        with self.assertRaises(HttpDenied):
            accept_list(p, listing(), NOW)
        s = ready(fixture_lease())
        object.__setattr__(s, "last_id", True)
        with self.assertRaises(HttpDenied):
            prepare_list(s, ToolInventory(), 2, NOW)
        valid = prepare_list(ready(fixture_lease()), ToolInventory(), 2, NOW)
        self.assertTrue(accept_list(valid, listing(), NOW)[1].complete)
