import unittest
from scripts.mst_remote_mcp_pin1315 import offline_pin

class OfflinePinTraversalBudgetTests(unittest.TestCase):
    def test_shared_tuple_expansion_is_bounded(self):
        value = (("x",)*256,)*256
        with self.assertRaisesRegex(ValueError,"OFFLINE_PIN_DENIED"):
            offline_pin(value,(),allow_tuples=True)
        self.assertEqual(offline_pin(("x",),(),allow_tuples=True),(tuple,((str,"x"),)))
