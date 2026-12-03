from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent_cycle789 import histories790
from swing_trading.synthetic_concurrent_sell769 import ConcurrentRoundTrip777,concurrent_sell774
from swing_trading.synthetic_multisell739 import multi_sell746
from test_synthetic_roundtrip779 import trip779


class Histories790Tests(unittest.TestCase):
    def test_terminal_phase_states_not_inferred_after_cutoff(self):
        t = trip779()
        h = histories790(t)
        self.assertEqual(len(h),4)
        self.assertTrue(all(x.result.filled==200 and x.cutoff==t.sell.final.as_of for x in h))
        p = t.sell.evidence.plan
        r = p.results[0]
        empty = replace(r.inventory,schedule=replace(r.inventory.schedule,sessions=()))
        e = replace(t.sell.evidence,plan=replace(p,results=(multi_sell746(empty),)),receipts=())
        with self.assertRaises(ValueError):
            histories790(ConcurrentRoundTrip777(t.buy,concurrent_sell774(e)))
