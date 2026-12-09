import unittest
from scripts.mst_remote_mcp_result1284 import structured_payload, ResultDenied

class StructuredBudgetTests(unittest.TestCase):
    def test_absent_schema_does_not_disable_payload_limits(self):
        self.assertEqual(structured_payload({"structuredContent":{"v":1}}),{"v":1})
        for value in (None, [], {"v":[0]*251}, {"v":float("inf")}):
            with self.assertRaises(ValueError):
                structured_payload({"structuredContent":value})
        nested=0
        for _ in range(10):
            nested=[nested]
        with self.assertRaises(ValueError):
            structured_payload({"structuredContent":{"v":nested}})
