import unittest
from scripts.mst_remote_mcp_binding1294 import BindingDenied, read_wire_snapshot
from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent

class ReadWireProviderBindingTests(unittest.TestCase):
    def test_exact_provider_resource_pair(self):
        for provider, url in (("UNKNOWN","https://fixture.invalid"),("DNSE","https://mcp.ssi.com.vn/mcp")):
            with self.assertRaisesRegex(BindingDenied,"BINDING_READ_WIRE_DENIED"):
                read_wire_snapshot(ReadCallIntent(provider,url,1,b"{}",()))
        self.assertEqual(read_wire_snapshot(ReadCallIntent("SSI","https://mcp.ssi.com.vn/mcp",1,b"{}",()))[:2],("SSI",1))
