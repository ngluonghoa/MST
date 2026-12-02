from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_roundtrip779 import RoundTripMarks781,roundtrip_states779
from swing_trading.synthetic_timeline719 import SnapshotMarks726
from swing_trading.synthetic_portfolio669 import PortfolioState674
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685
from swing_trading.synthetic_portfolio_actions689 import Mark695,remaining_holdings690
from test_synthetic_roundtrip779 import trip779


def marks781():
    t = trip779()
    observations = []
    for i,s in enumerate(roundtrip_states779(t)):
        liquidation = initial_liquidation685(s) if isinstance(s,PortfolioState674) else s
        keys = sorted({(h.instrument_id,h.venue) for h in remaining_holdings690(liquidation)})
        marks = tuple(Mark695(k,v,"mark-"+str(i),Fraction(10),s.as_of,s.as_of) for k,v in keys)
        observations.append(SnapshotMarks726(i,marks,0))
    return RoundTripMarks781(t,tuple(observations))


class Marks781Tests(unittest.TestCase):
    def test_full_causal_mark_coverage(self):
        e = marks781()
        self.assertEqual(len(e.points()),len(e.observations))
        self.assertEqual(e.points()[0].equity,e.trip.buy.plan.config.initial_cash)
        i = next(i for i,o in enumerate(e.observations) if o.marks)
        for obs in (e.observations[:-1],e.observations[:i]+(replace(e.observations[i],marks=()),)+e.observations[i+1:],
                    e.observations[:i]+(replace(e.observations[i],ordinal=i+1),)+e.observations[i+1:]):
            with self.assertRaises(ValueError):
                replace(e,observations=obs)
