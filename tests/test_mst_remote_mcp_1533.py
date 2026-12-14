import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, encode_message, decode_message

class RpcFiniteScalarPreflightTests(unittest.TestCase):
    def test_nonfinite_never_reaches_serializer(self):
        self.assertEqual(decode_message(encode_message({"x":[1.5]})),{"x":[1.5]})
        for value in (float("inf"),float("-inf"),float("nan")):
            with patch("scripts.mst_remote_mcp_runtime1189.json.dumps") as dumps:
                with self.assertRaisesRegex(RuntimeDenied,"MESSAGE_INVALID"):
                    encode_message({"x":[{"v":value}]})
                dumps.assert_not_called()
