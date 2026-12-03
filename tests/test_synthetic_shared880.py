from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_shared879 import Pool880
from test_synthetic_execution659 import T, Strategy, D
from test_synthetic_execution660 import VNAction
from test_synthetic_multisession729 import evidence729


def pool880():
    e = evidence729()
    q = replace(e.observations[0],available_shares=300)
    q2 = replace(q,observation_id="obs2",event_utc=T+timedelta(minutes=1),
                 known_utc=T+timedelta(minutes=1),available_shares=100)
    return Pool880("SYNTH",Strategy.SHORT,VNAction.BUY,replace(e,observations=(q,q2)),
                   e.observed_through,True)


class Pool880Tests(unittest.TestCase):
    def test_one_exact_causal_pool(self):
        p = pool880()
        q,q2 = p.evidence.observations
        for changes in ({"complete_fixture_inventory":False},{"instrument":"OTHER"},
                        {"cutoff":T},{"evidence":replace(p.evidence,observations=(q,replace(q2,event_utc=T,known_utc=T)))},
                        {"evidence":replace(p.evidence,observations=(replace(q,known_utc=T+timedelta(seconds=1)),q2))},
                        {"evidence":replace(p.evidence,observations=(replace(q,price=D("9.55")),q2))}):
            with self.assertRaises(ValueError):
                replace(p,**changes)
