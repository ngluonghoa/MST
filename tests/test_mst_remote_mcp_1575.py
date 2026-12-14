import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, _payload_budget


class DetachedKeyHookTests(unittest.TestCase):
    def test_nonexact_key_never_calls_length(self):
        class Text(str):
            def __len__(self):
                raise AssertionError("caller length invoked")
        _payload_budget({"x": [{"key": 1}]})
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_PAYLOAD_WIRE_DENIED"):
            _payload_budget({"x": [{Text("key"): 1}]})
