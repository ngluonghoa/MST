import unittest
from scripts.mst_remote_mcp_pin1315 import offline_pin

class PinPolicyEntryTests(unittest.TestCase):
    def test_depth_and_tuple_policy_identity(self):
        for depth in (-1, True, 17, 0.0):
            with self.assertRaisesRegex(ValueError,"OFFLINE_PIN_DENIED"):
                offline_pin("x", (), depth=depth)
        with self.assertRaisesRegex(ValueError,"OFFLINE_PIN_DENIED"):
            offline_pin(("x",), (), allow_tuples=1)
        self.assertEqual(offline_pin("x", ()), (str,"x"))
