import unittest
from scripts.mst_remote_mcp_output1274 import scalar_matches

class ScalarKindIdentityTests(unittest.TestCase):
    def test_nonexact_kind(self):
        class Text(str):
            pass
        self.assertFalse(scalar_matches(Text("integer"), 1))
        self.assertFalse(scalar_matches([], 1))
        self.assertTrue(scalar_matches("integer", 1))
