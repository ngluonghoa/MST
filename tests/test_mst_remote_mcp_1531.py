import unittest
from scripts.mst_remote_mcp_http1219 import ResponseEnvelope, HttpDenied

class HttpAggregateHeaderBudgetTests(unittest.TestCase):
    def test_cumulative_names_and_values(self):
        valid=tuple(("x", "a"*4095) for _ in range(16))
        self.assertEqual(ResponseEnvelope(200,valid,b"").headers,valid)
        with self.assertRaisesRegex(HttpDenied,"HTTP_HEADER_DENIED"):
            ResponseEnvelope(200,valid+(("y",""),),b"")
