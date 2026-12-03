import unittest
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_multi_cash979 import cost_curve986,events981


class MultiCostCurve986Tests(unittest.TestCase):
    def test_exact_required_cutoffs_and_single_capital(self):
        p = multi_cash979()
        rows = cost_curve986(p)
        self.assertEqual(tuple(r.at for r in rows),tuple(sorted(
            {p.buys.plan.cutoff,p.cutoff,*(x.event.at for x in events981(p))})))
        for r in rows:
            self.assertEqual(r.equity,p.buys.plan.config.initial_cash+r.realized_pnl)
