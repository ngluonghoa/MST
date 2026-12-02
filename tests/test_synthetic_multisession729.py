from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_multisession729 import SessionEvidence729
from test_synthetic_execution659 import T
from test_synthetic_execution661 import terms661
from test_synthetic_execution662 import session662
from test_synthetic_execution663 import liquidity663


def evidence729():
    s = session662()
    return SessionEvidence729(s,terms661(),(liquidity663(),),s.closed_utc,"fixture-r1")


class Evidence729Tests(unittest.TestCase):
    def test_exact_session_and_causal_observation_inventory(self):
        e = evidence729()
        q = e.observations[0]
        self.assertEqual(e.observed_through,e.session.closed_utc)
        for changes in ({"session":None},{"terms":None},{"revision":""},{"observed_through":T-timedelta(seconds=1)},
                        {"observations":(q,q)},{"observations":(None,)},{"observations":[q]},
                        {"observations":(replace(q,session_index=2),)},
                        {"observations":(replace(q,known_utc=e.observed_through+timedelta(seconds=1)),)}):
            with self.assertRaises(ValueError):
                replace(e,**changes)
