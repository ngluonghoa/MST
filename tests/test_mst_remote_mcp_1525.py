import unittest
from dataclasses import make_dataclass
from scripts.mst_remote_mcp_pin1315 import offline_pin

class PinDataclassCardinalityTests(unittest.TestCase):
    def test_field_count_before_projection(self):
        good=make_dataclass("Good",[(f"f{i}",int) for i in range(256)])
        bad=make_dataclass("Bad",[(f"f{i}",int) for i in range(257)])
        self.assertEqual(len(offline_pin(good(*([0]*256)),(good,))[1]),256)
        with self.assertRaisesRegex(ValueError,"OFFLINE_PIN_DENIED"):
            offline_pin(bad(*([0]*257)),(bad,))
