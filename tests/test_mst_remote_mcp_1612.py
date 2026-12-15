import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, object_children


class DirectOutputWireTests(unittest.TestCase):
    def test_allowed_extra_payload_cannot_exceed_wire_limit(self):
        schema = {"type": "object"}
        self.assertEqual(object_children(schema, {"x": [1.25]}), ())
        payload = {"x": [[1.2345678901234567e100] * 250 for _ in range(14)]}
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_PAYLOAD_WIRE_DENIED"):
            object_children(schema, payload)
