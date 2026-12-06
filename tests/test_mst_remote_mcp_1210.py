import unittest
from scripts.mst_remote_mcp_discovery1159 import *
P=remote_provider("SSI")
HOST="https://mcp.ssi.com.vn"

class PathTests(unittest.TestCase):
    def test_path_chars(self):
        for path in ('/a<bad>', '/a|b', '/a"b', '/a{b}', '/a^b'):
            with self.assertRaises(DiscoveryError):
                require_provider_url(HOST+path,P)
        self.assertEqual(require_provider_url(HOST+"/a-b_~.1",P),HOST+"/a-b_~.1")
