from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
import unittest
from swing_trading.synthetic_portfolio_actions689 import Action689
from test_synthetic_execution659 import T
from test_synthetic_portfolio676 import partial676


def action689(**changes):
    fill = partial676().lots[0].proof.fill
    a = Action689("split", "r1", fill.instrument_id, fill.venue,
                  T+timedelta(days=1), T+timedelta(days=1), Fraction(2))
    return replace(a, **changes)


class Action689Tests(unittest.TestCase):
    def test_explicit_causal_action(self):
        a = action689()
        self.assertEqual(a.split_ratio, 2)
        for changes in ({"action_id": ""}, {"venue": "?"}, {"known_utc": T},
                        {"split_ratio": None}, {"cash_per_share": Fraction(1)},
                        {"split_ratio": Fraction(0)}, {"split_ratio": 2},
                        {"synthetic_only": False}):
            with self.assertRaises(ValueError):
                replace(a, **changes)
