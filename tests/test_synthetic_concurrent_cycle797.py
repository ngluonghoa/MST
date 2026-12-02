from fractions import Fraction
import unittest
from swing_trading.synthetic_concurrent_cycle789 import ConcurrentChain795,execution797
from test_synthetic_concurrent_cycle793 import cycles793


class Execution797Tests(unittest.TestCase):
    def test_exact_order_denominators_and_initial_capital_turnover(self):
        a,b = cycles793()
        x = execution797(ConcurrentChain795((a,b)))
        self.assertEqual(x,execution797(ConcurrentChain795((a,))))
        self.assertEqual((x.fills.submitted,x.fills.requested_shares,x.fills.executed_shares),(4,800,800))
        self.assertEqual(x.fills.share_fill_rate,Fraction(1))
        self.assertEqual(x.turnover.two_sided_turnover,
            (x.turnover.buy_notional+x.turnover.sell_notional)/x.turnover.initial_cash)
