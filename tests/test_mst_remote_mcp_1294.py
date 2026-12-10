import unittest
from scripts.mst_remote_mcp_http1219 import WireRequest
from scripts.mst_remote_mcp_binding1294 import wire_snapshot, BindingDenied

class WireSnapshotTests(unittest.TestCase):
    def test_detached_wire_and_ambiguous_headers(self):
        w=WireRequest("https://fixture.invalid",b"{}",(("Header","fixture"),))
        original=wire_snapshot(w)
        object.__setattr__(w,"body",b'{"other":1}')
        self.assertNotEqual(original,wire_snapshot(w))
        for headers in ((("X","one"),("x","two")), (("X",[]),)):
            with self.assertRaises(BindingDenied):
                wire_snapshot(WireRequest("https://fixture.invalid",b"{}",headers))
