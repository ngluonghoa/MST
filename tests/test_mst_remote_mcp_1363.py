import unittest
from hashlib import sha256

from scripts.mst_remote_mcp_runtime1189 import encode_message
from scripts.mst_remote_mcp_output1274 import validate_output, OutputDenied


class DirectOutputWireBudgetTests(unittest.TestCase):
    def test_invalid_unicode_and_oversized_direct_payload_denied(self):
        schema = encode_message({"type": "object"})
        digest = sha256(schema).hexdigest()
        for value in ({"key": "\ud800"}, {"\udfff": 1}, {"key": "x" * 65536}):
            with self.assertRaises(OutputDenied):
                validate_output(schema, digest, value)

    def test_valid_unicode_direct_payload_still_accepted(self):
        schema = encode_message({"type": "object"})
        validate_output(schema, sha256(schema).hexdigest(), {"key": "\U0001f600"})
