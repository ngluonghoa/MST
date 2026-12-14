import unittest
from scripts.mst_remote_mcp_pin1315 import offline_pin

class PinTypeAllowlistTests(unittest.TestCase):
    def test_nonexact_allowlist_denied(self):
        class Tuple(tuple):
            pass
        for allowed in ([], Tuple(), (object(),), (str,)*65):
            with self.assertRaisesRegex(ValueError,"OFFLINE_PIN_DENIED"):
                offline_pin("x", allowed)
        self.assertEqual(offline_pin("x", (str,)), (str,"x"))
