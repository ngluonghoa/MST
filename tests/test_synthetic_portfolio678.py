from dataclasses import replace
from datetime import timedelta
import unittest

from swing_trading.synthetic_portfolio669 import (
    _encode678, initial_portfolio674, portfolio_report678,
)
from test_synthetic_execution659 import T
from test_synthetic_portfolio671 import config671
from test_synthetic_portfolio676 import partial676, reserved676


class Report678Tests(unittest.TestCase):
    def test_exact_deterministic_snapshot_report_is_not_trading_authority(self):
        s = partial676()
        a = portfolio_report678(s)
        self.assertEqual(a,portfolio_report678(s))
        self.assertEqual(len(a.digest),64)
        self.assertEqual((a.cash,a.cash_reserved,a.available_cash,a.total_risk),
                         (s.cash,s.cash_reserved,s.available_cash,s.total_risk))
        self.assertEqual((a.positions,a.open_orders),(1,1))
        self.assertFalse(a.live_action_eligible)
        self.assertEqual(a.decision,"NO_TRADE")
        for other in (initial_portfolio674(config671()), reserved676(),
                      replace(s,as_of=T+timedelta(seconds=1))):
            self.assertNotEqual(a.digest,portfolio_report678(other).digest)
        with self.assertRaises(ValueError):
            portfolio_report678(None)
        with self.assertRaises(TypeError):
            _encode678(object())
