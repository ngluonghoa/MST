import unittest
from hashlib import sha256

from scripts.mst_remote_mcp_runtime1189 import encode_message
from scripts.mst_remote_mcp_output1274 import load_output, OutputDenied


class OutputSchemaDigestTypeTests(unittest.TestCase):
    def test_equal_subclass_digest_cannot_replace_exact_hash(self):
        class Forged(str):
            def __eq__(self, other):
                return True

            def __ne__(self, other):
                return False

        b = encode_message({"type": "object"})
        with self.assertRaises(OutputDenied):
            load_output(b, Forged("0" * 64))
        self.assertEqual(load_output(b, sha256(b).hexdigest()), {"type": "object"})
