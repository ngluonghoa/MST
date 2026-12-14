import unittest
from scripts.mst_remote_mcp_output1274 import _payload_budget, OutputDenied

class PayloadKeyByteTests(unittest.TestCase):
    def test_multibyte_key_boundary(self):
        _payload_budget({"é"*64: 1})
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_PAYLOAD_WIRE_DENIED"):
            _payload_budget({"é"*65: 1})
