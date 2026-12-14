import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, encode_message, decode_message

class RpcUtf8WorkBudgetTests(unittest.TestCase):
    def test_multibyte_text_charged_before_serializer(self):
        self.assertEqual(decode_message(encode_message({"x":"é"*100}))["x"],"é"*100)
        with patch("scripts.mst_remote_mcp_runtime1189.json.dumps") as dumps:
            with self.assertRaisesRegex(RuntimeDenied,"MESSAGE_INVALID"):
                encode_message({"x":["é"*20000,"é"*20000]})
            dumps.assert_not_called()
