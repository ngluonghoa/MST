from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_portfolio_actions689 import ActionState693, apply_action693
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685
from test_synthetic_portfolio676 import partial676
from test_synthetic_portfolio_actions689 import action689
from test_synthetic_portfolio_actions692 import dividend692


def state693():
    return ActionState693(initial_liquidation685(partial676()))


def action_state693():
    s = apply_action693(state693(),action689())
    t = s.as_of+timedelta(days=1)
    return apply_action693(s,dividend692(effective_utc=t,known_utc=t))


class State693Tests(unittest.TestCase):
    def test_frozen_replay_and_exact_entitlement(self):
        s = action_state693()
        self.assertEqual(s.holdings[0].shares,200)
        self.assertEqual(s.entitlements[0].amount,100*s.holdings[0].unit_multiplier)
        self.assertEqual(s.as_of,s.actions[-1].known_utc)
        self.assertEqual(state693().holdings[0].shares,100)
        for a in (action689(), replace(s.actions[-1], action_id="new"), None):
            with self.assertRaises(ValueError):
                apply_action693(s,a)
        with self.assertRaises(ValueError):
            apply_action693(state693(),action689(instrument_id="missing"))
        with self.assertRaises(ValueError):
            ActionState693(s.base,[])
