from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
import unittest

from swing_trading.synthetic_portfolio669 import initial_portfolio674, reserve_order675, apply_buy676
from test_synthetic_execution659 import T
from test_synthetic_execution663 import liquidity663
from test_synthetic_portfolio669 import proof669
from test_synthetic_portfolio670 import risk670
from test_synthetic_portfolio671 import config671


def reserved676():
    r = risk670()
    return reserve_order675(initial_portfolio674(config671()),r)


def partial676():
    s = reserved676()
    r = s.reservations[0].risk
    return apply_buy676(s,proof669(r.order,r.terms))


class Apply676Tests(unittest.TestCase):
    def test_partial_then_full_acquisition_conserves_cash_risk(self):
        s = reserved676()
        r = s.reservations[0].risk
        p = proof669(r.order,r.terms)
        a = apply_buy676(s,p)
        self.assertEqual(a.cash, Fraction(404805,100))
        self.assertEqual(a.cash_reserved,1002)
        self.assertEqual(a.total_risk,s.total_risk)
        self.assertEqual(len(a.lots),1)
        t = T+timedelta(seconds=1)
        q = replace(liquidity663(),observation_id="next",event_utc=t,known_utc=t)
        b = apply_buy676(a,proof669(r.order,r.terms,(q,),100,t))
        self.assertEqual((b.cash_reserved,len(b.lots)),(0,2))
        self.assertEqual(b.cash,Fraction(309610,100))
        self.assertEqual(b.total_risk,s.total_risk)
        for bad in (p, proof669(r.order,r.terms,remaining=100), proof669(), None):
            with self.assertRaises(ValueError):
                apply_buy676(a,bad)
        with self.assertRaises(ValueError):
            apply_buy676(replace(s,as_of=t),p)
        with self.assertRaises(ValueError):
            apply_buy676(b,p)
