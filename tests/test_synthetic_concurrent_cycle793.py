from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
import unittest
from swing_trading.synthetic_concurrent_cycle789 import ClosedConcurrent792,funding793,next_config793
from swing_trading.synthetic_concurrent759 import ConcurrentPlan760,concurrent_result765
from swing_trading.synthetic_concurrent_sell769 import ConcurrentSellPlan769,ConcurrentReceipts771,ConcurrentRoundTrip777,concurrent_sell774
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685
from swing_trading.synthetic_roundtrip779 import RoundTripMarks781,roundtrip_states779
from swing_trading.synthetic_timeline719 import SnapshotMarks726
from test_synthetic_roundtrip781 import marks781


def cycles793():
    first = ClosedConcurrent792(marks781())
    at = first.evidence.trip.sell.final.as_of+timedelta(days=1)
    config = next_config793(first,at,risk_limit=Fraction(500),max_instruments=2)
    buy = concurrent_result765(ConcurrentPlan760(config,at,()))
    plan = ConcurrentSellPlan769(initial_liquidation685(buy.final),at,())
    trip = ConcurrentRoundTrip777(buy,concurrent_sell774(ConcurrentReceipts771(plan,at,())))
    obs = tuple(SnapshotMarks726(i,(),0) for i,_ in enumerate(roundtrip_states779(trip)))
    return first,ClosedConcurrent792(RoundTripMarks781(trip,obs))


class Funding793Tests(unittest.TestCase):
    def test_explicit_settled_rollover(self):
        a,b = cycles793()
        c = b.evidence.trip.buy.plan.config
        funding793(a,c)
        self.assertEqual(c.initial_cash,a.settled_cash)
        for changes in ({"account_id":"other"},{"initial_cash":c.initial_cash+1},
                        {"frozen_utc":a.evidence.trip.sell.final.as_of-timedelta(seconds=1)}):
            with self.assertRaises(ValueError):
                funding793(a,replace(c,**changes))
