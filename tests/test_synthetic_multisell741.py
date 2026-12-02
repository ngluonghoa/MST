from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_multisell739 import sell_candidates741
from test_synthetic_multisell740 import inventory740
from test_synthetic_execution659 import T,D


class Candidates741Tests(unittest.TestCase):
    def test_sell_limit_and_no_ambiguous_or_delayed_quotes(self):
        a = inventory740()
        x,y = a.schedule.sessions
        q = x.observations[0]
        self.assertEqual(sell_candidates741(a),(q,y.observations[0]))
        below = replace(x,observations=(replace(q,price=D("9.5")),))
        self.assertEqual(sell_candidates741(replace(a,schedule=replace(a.schedule,sessions=(below,y)))),y.observations)
        for bad in (replace(x,observations=(q,replace(q,observation_id="tie"))),
                    replace(x,observations=(replace(q,known_utc=T+timedelta(seconds=1)),))):
            with self.assertRaises(ValueError):
                sell_candidates741(replace(a,schedule=replace(a.schedule,sessions=(bad,y))))
        with self.assertRaises(ValueError):
            sell_candidates741(None)
