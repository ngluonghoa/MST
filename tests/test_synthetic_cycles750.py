from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
import unittest
from swing_trading.synthetic_cycles749 import next_config750,validate_funding750
from test_synthetic_cycles749 import cycle749


def second750():
    c = cycle749()
    config = next_config750(c,c.final.as_of+timedelta(days=1),risk_limit=Fraction(500),max_instruments=2)
    return c,cycle749("second",config)


class Funding750Tests(unittest.TestCase):
    def test_rollover_exact_settled_cash_and_explicit_risk(self):
        a,b = second750()
        self.assertEqual(b.timeline.config.initial_cash,a.settled_cash)
        validate_funding750(a,b.timeline.config)
        for changes in ({"account_id":"other"},{"initial_cash":b.timeline.config.initial_cash+1},
                        {"frozen_utc":a.final.as_of-timedelta(seconds=1)}):
            with self.assertRaises(ValueError):
                validate_funding750(a,replace(b.timeline.config,**changes))
        with self.assertRaises(ValueError):
            next_config750(a,a.final.as_of,risk_limit=a.settled_cash+1,max_instruments=2)
        with self.assertRaises(ValueError):
            next_config750(None,a.final.as_of,risk_limit=Fraction(1),max_instruments=1)
