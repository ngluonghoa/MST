import unittest
from scripts.mst_remote_mcp_result1284 import text_content, ResultDenied

class DirectTextBlockIdentityTests(unittest.TestCase):
    def test_discriminator_and_keys_exact(self):
        class TextAlias(str):
            pass
        class Equal:
            def __eq__(self, other):
                return True
            def __ne__(self, other):
                return False
        for block in ({"type": TextAlias("text"), "text": "{}"}, {"type": Equal(), "text": "{}"},
                      {TextAlias("type"): "text", "text": "{}"}):
            with self.assertRaisesRegex(ResultDenied, "RESULT_TEXT_BLOCK_UNSUPPORTED"):
                text_content(block)
        self.assertEqual(text_content({"type": "text", "text": "{}"}), "{}")
