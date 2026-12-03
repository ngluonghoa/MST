from dataclasses import replace
import unittest
from swing_trading.synthetic_forward859 import operational866, State861, Decision862
from test_synthetic_forward863 import pair863
from test_synthetic_forward865 import inventory865


class Operational866Tests(unittest.TestCase):
    def test_explicit_unready_and_missing_delivery_denominators(self):
        i = inventory865()
        r = operational866(i)
        self.assertEqual((r.requested, dict(r.quality_counts)["MISSING"]), (2, 1))
        self.assertEqual((r.expected_deliveries, r.delivered, r.missing_deliveries), (2, 1, 1))
        self.assertEqual(r.candidate_mean_ready_latency_us, 0)
        p = pair863(0, State861.ERROR, Decision862.NOT_EVALUATED, Decision862.NOT_EVALUATED)
        z = operational866(replace(i, pairs=(p, i.pairs[1]), deliveries=()))
        self.assertIsNone(z.candidate_mean_ready_latency_us)
        self.assertEqual(z.expected_deliveries, 0)
