import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, encode_message
from scripts.mst_remote_mcp_discovery1159 import bounded_json_wire_size


class RpcWirePreflightTests(unittest.TestCase):
    def test_escaped_payload_is_denied_before_whole_body_serialization(self):
        import json
        original = json.dumps
        def guarded(value, *args, **kwargs):
            if type(value) is dict:
                self.fail("oversized RPC reached whole-object serialization")
            return original(value, *args, **kwargs)
        with patch("scripts.mst_remote_mcp_runtime1189.json.dumps", side_effect=guarded):
            with self.assertRaisesRegex(RuntimeDenied, "MESSAGE_SIZE_DENIED"):
                encode_message({"x": "é" * 12000})
        obj = {"x": ("é", 1.25, None, False)}
        self.assertEqual(bounded_json_wire_size(obj, allow_tuples=True), len(encode_message(obj)))
