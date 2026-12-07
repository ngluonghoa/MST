import unittest
from scripts.mst_remote_mcp_discovery1159 import *
P=remote_provider("SSI")
HOST="https://mcp.ssi.com.vn"

class NumericTests(unittest.TestCase):
    def test_finite_numbers_and_large_integer_failure(self):
        for b in (b'{"x":1e999}',b'{"x":-1e999}',b'{"x":'+b'9'*5000+b'}'):
            with self.assertRaises(DiscoveryError):
                decode_metadata(b)
        self.assertEqual(decode_metadata(b'{"x":1.25}')["x"],1.25)
