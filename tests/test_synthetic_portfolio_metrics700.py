import unittest
from swing_trading.synthetic_portfolio_metrics699 import AllocationOutcome700, allocation_outcomes700
from test_synthetic_portfolio_metrics699 import scope699


class Allocation700Tests(unittest.TestCase):
    def test_exact_proceeds_pnl_and_duration(self):
        s = scope699()
        a, = allocation_outcomes700(s)
        self.assertEqual(a.proceeds,s.state.sales[0].proceeds)
        self.assertEqual(a.net_pnl,s.state.sales[0].net_pnl)
        self.assertEqual(a.holding_seconds,0)
        self.assertEqual(allocation_outcomes700(scope699(False)),())
        for args in ((None,a.allocation),(a.sale,None)):
            with self.assertRaises(ValueError):
                AllocationOutcome700(*args)
        with self.assertRaises(ValueError):
            allocation_outcomes700(None)
