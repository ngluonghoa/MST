import unittest
from hashlib import sha256
from unittest.mock import patch
from scripts.mst_remote_mcp_output1274 import OutputDenied, load_output

class OutputSchemaHashBudgetTests(unittest.TestCase):
    def test_invalid_size_never_hashed(self):
        valid=b'{"type":"object"}'
        self.assertEqual(load_output(valid,sha256(valid).hexdigest()),{"type":"object"})
        with patch("scripts.mst_remote_mcp_output1274.sha256") as digest:
            for bad in (b"",b"x"*65537):
                with self.assertRaisesRegex(OutputDenied,"OUTPUT_IDENTITY_DENIED"):
                    load_output(bad,"0"*64)
            digest.assert_not_called()
