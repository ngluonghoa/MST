import unittest
from datetime import timedelta
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_cash979 import cash983,trace982


class MultiAsOf983Tests(unittest.TestCase):
    def test_no_future_cash_and_exact_asof(self):
        p = multi_cash979()
        rows = trace982(p)
        for row in rows:
            expected = next(r for r in reversed(rows) if r.at==row.at)
            self.assertEqual(cash983(p,row.at),expected)
        for at in (p.buys.plan.cutoff-timedelta(seconds=1),p.cutoff+timedelta(seconds=1)):
            with self.assertRaises(ValueError):
                cash983(p,at)
