import unittest
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, decode_metadata

class InboundDepthTests(unittest.TestCase):
    def test_depth_bound(self):
        def body(n):
            return b'{"v":' + b'[' * n + b'0' + b']' * n + b'}'
        self.assertIsInstance(decode_metadata(body(63)), dict)
        with self.assertRaisesRegex(DiscoveryError, "METADATA_INVALID_JSON"):
            decode_metadata(body(64))
