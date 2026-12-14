import unittest
from scripts.mst_remote_mcp_pin1315 import offline_pin

class PinSetUtf8BudgetTests(unittest.TestCase):
    def test_aggregate_multibyte_members(self):
        value=frozenset({"é"*262144,"ô"*262144})
        self.assertEqual(offline_pin(value,()),(frozenset,value))
        for bad in (value|{"a"},frozenset({"\ud800"})):
            with self.assertRaisesRegex(ValueError,"OFFLINE_PIN_DENIED"):
                offline_pin(bad,())
