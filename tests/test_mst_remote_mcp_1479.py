import unittest
from scripts.mst_remote_mcp_result1284 import content_matches

class DirectRepresentationBudgetTests(unittest.TestCase):
    def test_canonical_agreement_does_not_waive_payload_bound(self):
        for bad in ({"x":[0]*251}, {"x":(1,)}, []):
            with self.assertRaises(ValueError):
                content_matches(bad,bad)
        self.assertEqual(len(content_matches({"x":[1]}, {"x":[1]})), 64)
