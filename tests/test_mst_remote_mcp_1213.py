import unittest
from scripts.mst_remote_mcp_discovery1159 import *
P=remote_provider("SSI")
HOST="https://mcp.ssi.com.vn"

class CapabilityFieldsTests(unittest.TestCase):
    def test_invalid_response_even_without_code_grant(self):
        e=AuthorizationMetadata(HOST,HOST+"/a",HOST+"/t",None)
        with self.assertRaises(DiscoveryError):
            advertised_capabilities({"response_types_supported": "code"},e)
        self.assertFalse(advertised_capabilities({"response_types_supported":["code"]},e).authorization_code)
