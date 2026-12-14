import unittest
from scripts.mst_remote_mcp_pin1315 import offline_pin

class PinUtf8BudgetTests(unittest.TestCase):
    def test_text_wire_budget_and_invalid_unicode(self):
        value="é"*524288
        self.assertEqual(offline_pin(value,()),(str,value))
        for bad in (value+"é","\ud800"):
            with self.assertRaisesRegex(ValueError,"OFFLINE_PIN_DENIED"):
                offline_pin(bad,())
