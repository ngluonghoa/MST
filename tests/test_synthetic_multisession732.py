from dataclasses import replace
import unittest
from swing_trading.synthetic_multisession729 import MatchStep732
from swing_trading.synthetic_execution659 import simulate_fill665
from test_synthetic_multisession730 import schedule730


def step732():
    s = schedule730()
    e = s.sessions[0]
    q = e.observations[0]
    f = simulate_fill665(s.order,e.terms,e.session,(q,),q.event_utc,
                        remaining=s.order.shares,complete_inventory=True)
    return MatchStep732(s.order,e,q,s.order.shares,f)


class Step732Tests(unittest.TestCase):
    def test_exact_recomputed_partial_step(self):
        s = step732()
        self.assertEqual(s.fill.shares,100)
        for changes in ({"order":None},{"evidence":None},{"observation":None},
                        {"observation":replace(s.observation,observation_id="missing")},
                        {"remaining":0},{"fill":replace(s.fill,shares=200)},{"fill":None}):
            with self.assertRaises(ValueError):
                replace(s,**changes)
