from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_cycles749 import CycleChain752,ChainCurve757
from swing_trading.synthetic_timeline719 import SnapshotMarks726,TimelineCurve727
from swing_trading.synthetic_portfolio_actions689 import Mark695
from swing_trading.synthetic_portfolio669 import PortfolioState674
from test_synthetic_cycles750 import second750


def curve757(c):
    observations = []
    for i,s in enumerate(c.timeline.states()):
        lots = s.lots if isinstance(s,PortfolioState674) else s.base.lots
        has_position = bool(lots) if isinstance(s,PortfolioState674) else bool(s.held_shares)
        marks = ()
        if has_position:
            f = lots[0].proof.fill
            marks = (Mark695(f.instrument_id,f.venue,"mark",Fraction(9),s.as_of,s.as_of),)
        observations.append(SnapshotMarks726(i,marks,0))
    return TimelineCurve727(c.timeline,tuple(observations))


class Curve757Tests(unittest.TestCase):
    def test_global_peak_not_reset_at_cycle_boundary(self):
        chain = CycleChain752(second750())
        curves = tuple(curve757(c) for c in chain.cycles)
        r = ChainCurve757(chain,curves)
        values = r.values()
        self.assertEqual(values[0],chain.initial_cash)
        self.assertEqual(values[-1],chain.final_cash)
        expected = max((max(values[:i+1])-v)/max(values[:i+1]) for i,v in enumerate(values))
        self.assertEqual(r.max_drawdown,expected)
        for bad in ((),curves[::-1],(curves[0],None)):
            with self.assertRaises(ValueError):
                ChainCurve757(chain,bad)
        with self.assertRaises(ValueError):
            ChainCurve757(None,curves)
