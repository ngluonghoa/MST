from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_concurrent759 import replay_states764
from test_synthetic_concurrent760 import plan760


class Replay764Tests(unittest.TestCase):
    def test_shared_cash_risk_and_concurrency_at_every_transition(self):
        p = plan760()
        states = replay_states764(p)
        self.assertEqual(len(states),7)
        self.assertEqual(len(states[-1].lots),4)
        self.assertEqual(states[-1].reservations,())
        self.assertTrue(all(s.cash_reserved<=s.cash and s.total_risk<=p.config.risk_limit for s in states))
        for changes in ({"risk_limit":Fraction(300)},{"initial_cash":Fraction(3000)},{"max_instruments":1}):
            with self.assertRaises(ValueError):
                replay_states764(replace(p,config=replace(p.config,**changes)))
