import unittest
from scripts.mst_remote_mcp_pin1315 import offline_pin

class OfflinePinScalarBudgetTests(unittest.TestCase):
    def test_aggregate_scalar_payload_budget(self):
        unit=b"x"*8192
        good=(unit,)*128
        self.assertEqual(len(offline_pin(good,(),allow_tuples=True)[1]),128)
        for bad in ((unit,)*129, "x"*1048577, frozenset({"y"*1048577})):
            with self.assertRaisesRegex(ValueError,"OFFLINE_PIN_DENIED"):
                offline_pin(bad,(),allow_tuples=True)
