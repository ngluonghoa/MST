from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_multisession729 import BuySchedule730, SessionEvidence729
from test_synthetic_execution659 import T
from test_synthetic_portfolio670 import risk670
from test_synthetic_multisession729 import evidence729


def schedule730():
    a = evidence729()
    t = T+timedelta(hours=6)
    s = replace(a.session,session_index=2,opened_utc=t,closed_utc=t+timedelta(hours=4))
    q = replace(a.observations[0],observation_id="second",session_index=2,event_utc=t,known_utc=t)
    b = SessionEvidence729(s,a.terms,(q,),t,"fixture-r2")
    return BuySchedule730(risk670().order,t,"calendar",(a,b),True)


class Schedule730Tests(unittest.TestCase):
    def test_explicit_multisession_inventory(self):
        s = schedule730()
        self.assertEqual(len(s.sessions),2)
        a,b = s.sessions
        for changes in ({"order":None},{"complete_fixture_inventory":False},{"calendar_revision":"other"},
                        {"sessions":(b,a)},{"sessions":(a,a)},{"sessions":(None,)},
                        {"sessions":(a,replace(b,observations=(replace(b.observations[0],observation_id=a.observations[0].observation_id),)))},
                        {"sessions":(replace(a,observed_through=T),b)}):
            with self.assertRaises(ValueError):
                replace(s,**changes)
