import unittest
from scripts.mst_remote_mcp_result1284 import content_block, ResultDenied

class DirectContentEnvelopeTests(unittest.TestCase):
    def test_nonexact_envelope_cannot_look_absent(self):
        class Alias(dict):
            pass
        class Key(str):
            pass
        for result in ([], Alias(), {Key("content"): [{"type": "text", "text": "{}"}]}):
            with self.assertRaisesRegex(ResultDenied, "RESULT_CONTENT_CARDINALITY_UNSUPPORTED"):
                content_block(result)
        self.assertIsNone(content_block({}))
        block = {"type": "text", "text": "{}"}
        self.assertEqual(content_block({"content": [block]}), block)
