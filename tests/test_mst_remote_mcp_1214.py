import unittest
from scripts.mst_remote_mcp_discovery1159 import *
P=remote_provider("SSI")
HOST="https://mcp.ssi.com.vn"

class CapabilityTokenTests(unittest.TestCase):
    def test_duplicate_and_malformed(self):
        e=AuthorizationMetadata(HOST,HOST+"/a",HOST+"/t",None)
        for vals in (["code","code"],[""],["x"*257],["code\n"],[{}]):
            with self.assertRaises(DiscoveryError):
                advertised_capabilities({"response_types_supported":vals},e)
