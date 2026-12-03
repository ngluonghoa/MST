import unittest
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_cash979 import events981
from swing_trading.synthetic_multi_mark989 import cutoffs989


class MultiMarkCutoffs989Tests(unittest.TestCase):
    def test_exact_event_and_local_cutoff_inventory(self):
        p = multi_cash979()
        times = cutoffs989(p)
        self.assertEqual(times,tuple(sorted({p.buys.plan.cutoff,p.cutoff,
            *(e.event.at for e in events981(p)),
            *(b.replay.plan.sells.orders.calendar.cutoff for b in p.books)})))
