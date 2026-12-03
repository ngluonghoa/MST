from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_shared_sessions889 import Calendar889
from test_synthetic_shared880 import pool880
from test_synthetic_execution659 import T


def calendar889():
    a = pool880()
    s = a.evidence.session
    shift = timedelta(days=1)
    session = replace(s,session_index=2,opened_utc=s.opened_utc+shift,closed_utc=s.closed_utc+shift)
    quotes = tuple(replace(q,observation_id=q.observation_id+"-2",session_index=2,
                           event_utc=q.event_utc+shift,known_utc=q.known_utc+shift)
                   for q in a.evidence.observations)
    e = replace(a.evidence,session=session,observations=quotes,observed_through=session.closed_utc)
    b = replace(a,evidence=e,cutoff=session.closed_utc)
    return Calendar889((a,b),b.cutoff)


class Calendar889Tests(unittest.TestCase):
    def test_consecutive_complete_sessions(self):
        c = calendar889()
        a,b = c.pools
        self.assertEqual(len(c.pools),2)
        for changes in ({"pools":()},{"pools":(b,a)},{"cutoff":T},{"pools":(a,a)}):
            with self.assertRaises(ValueError):
                replace(c,**changes)
