import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, encode_message, decode_message

class RpcIntegerWorkBudgetTests(unittest.TestCase):
    def test_aggregate_decimal_conversion_bound(self):
        value=1 << 1023
        self.assertEqual(decode_message(encode_message({"x":[value]*100}))["x"],[value]*100)
        with patch("scripts.mst_remote_mcp_runtime1189.json.dumps") as dumps:
            with self.assertRaisesRegex(RuntimeDenied,"MESSAGE_INVALID"):
                encode_message({"x":[value]*256})
            dumps.assert_not_called()
