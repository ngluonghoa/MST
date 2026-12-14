import unittest
from scripts.mst_remote_mcp_output1274 import scalar_matches

class OutputStringWireBudgetTests(unittest.TestCase):
    def test_exact_utf8_byte_limit(self):
        self.assertTrue(scalar_matches("string","a"*65536))
        self.assertTrue(scalar_matches("string","é"*32768))
        self.assertFalse(scalar_matches("string","a"*65537))
        self.assertFalse(scalar_matches("string","é"*32769))
