from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_portfolio_actions689 import EquityPoint697, settle_dividend694
from test_synthetic_portfolio_actions694 import dividend_state694, receipt694
from test_synthetic_portfolio_actions695 import mark695


def point697():
    s = dividend_state694()
    return EquityPoint697(s,(mark695(),),s.as_of,86400)


class Equity697Tests(unittest.TestCase):
    def test_receivable_becomes_cash_without_double_counting(self):
        a = point697()
        b = replace(a,state=settle_dividend694(a.state,receipt694()),cutoff=receipt694().known_utc)
        self.assertEqual(b.equity,a.equity)
        self.assertEqual(b.receivables,0)
        self.assertEqual(b.settled_cash-a.settled_cash,a.receivables)
        self.assertEqual(a.settled_cash,a.state.actions.base.base.cash)
        for changes in ({"state":None},{"marks":()},{"cutoff":a.cutoff-timedelta(seconds=1)}):
            with self.assertRaises(ValueError):
                replace(a,**changes)
