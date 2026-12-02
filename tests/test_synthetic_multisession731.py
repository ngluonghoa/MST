from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_multisession729 import candidates731
from test_synthetic_execution659 import T,D
from test_synthetic_multisession730 import schedule730


class Candidates731Tests(unittest.TestCase):
    def test_earliest_causal_eligible_observation_across_sessions(self):
        s = schedule730()
        a,b = s.sessions
        q = a.observations[0]
        self.assertEqual(candidates731(s),(q,b.observations[0]))
        expensive = replace(a,observations=(replace(q,price=D("11")),))
        self.assertEqual(candidates731(replace(s,sessions=(expensive,b))),b.observations)
        for bad in (replace(a,observations=(q,replace(q,observation_id="tie"))),
                    replace(a,observations=(replace(q,known_utc=T+timedelta(seconds=1)),))):
            with self.assertRaises(ValueError):
                candidates731(replace(s,sessions=(bad,b)))
        with self.assertRaises(ValueError):
            candidates731(None)
