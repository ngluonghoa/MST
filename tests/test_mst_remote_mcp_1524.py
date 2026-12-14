import unittest
from scripts.mst_remote_mcp_pin1315 import offline_pin

class PinIntegerMagnitudeTests(unittest.TestCase):
    def test_integer_magnitude_consumes_aggregate_budget(self):
        x=1 << 65535
        self.assertEqual(len(offline_pin((x,)*128,(),allow_tuples=True)[1]),128)
        for bad in ((x,)*129,(-x,)*129):
            with self.assertRaisesRegex(ValueError,"OFFLINE_PIN_DENIED"):
                offline_pin(bad,(),allow_tuples=True)
