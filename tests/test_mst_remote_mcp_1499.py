import unittest
from scripts.mst_remote_mcp_pin1315 import offline_pin

class ImmutableSetBudgetTests(unittest.TestCase):
    def test_set_members_consume_budget(self):
        good = frozenset(str(i) for i in range(256))
        self.assertEqual(offline_pin(good,()),(frozenset,good))
        for value in (good|{"extra"},(good,)*256):
            with self.assertRaisesRegex(ValueError,"OFFLINE_PIN_DENIED"):
                offline_pin(value,(),allow_tuples=True)
