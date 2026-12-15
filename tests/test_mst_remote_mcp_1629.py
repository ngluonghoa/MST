import unittest
import json
from scripts.mst_remote_mcp_runtime1189 import ReadCallIntent, RuntimeDenied, read_result


class DirectReadEnvelopeWireTests(unittest.TestCase):
    def test_ignored_metadata_cannot_escape_canonical_wire_budget(self):
        intent = ReadCallIntent("SSI", "https://mcp.ssi.com.vn/mcp", 3, b"", ())
        def response(meta):
            return json.dumps({"jsonrpc": "2.0", "id": 3, "result": {"structuredContent": {}, "_meta": meta}}, ensure_ascii=False).encode("utf-8")
        self.assertEqual(read_result(intent, response({"x": "ok"}))[0], {})
        wire = response({"x": "é" * 12000})
        self.assertLess(len(wire), 65536)
        with self.assertRaisesRegex(RuntimeDenied, "TOOL_RESULT_DENIED"):
            read_result(intent, wire)
