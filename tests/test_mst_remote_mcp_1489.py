import unittest
from scripts.mst_remote_mcp_binding1294 import BindingDenied, wire_snapshot
from scripts.mst_remote_mcp_http1219 import WireRequest

class WireResourceLexicalTests(unittest.TestCase):
    def test_resource_lexical_boundary(self):
        for url in ("https://fixture.invalid/é","https://fixture.invalid/a b","https://fixture.invalid/\r\n","https://fixture.invalid/\x7f"):
            with self.assertRaisesRegex(BindingDenied,"BINDING_WIRE_DENIED"):
                wire_snapshot(WireRequest(url,b"{}",()))
        self.assertEqual(wire_snapshot(WireRequest("https://fixture.invalid",b"{}",()))[0],"https://fixture.invalid")
