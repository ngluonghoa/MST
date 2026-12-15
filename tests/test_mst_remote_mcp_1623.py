import unittest
from scripts.mst_remote_mcp_result1284 import ResultDenied, structured_payload, content_block, metadata_presence


class DirectResultEnvelopeWireTests(unittest.TestCase):
    def test_ignored_fields_do_not_escape_full_envelope_budget(self):
        valid = {"structuredContent": {"symbol": "FPT"}, "_meta": {}}
        self.assertEqual(structured_payload(valid), {"symbol": "FPT"})
        self.assertIsNone(content_block(valid))
        self.assertTrue(metadata_presence(valid))
        for extra in ({"unknown": object()}, {"unknown": "é" * 12000}):
            value = dict(valid, _meta=extra)
            for check in (structured_payload, content_block, metadata_presence):
                with self.assertRaises(ResultDenied):
                    check(value)
