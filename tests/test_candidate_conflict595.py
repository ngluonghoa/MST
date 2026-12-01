"""§595 simultaneous candidate conflict, without suppressing either side."""
from dataclasses import replace
import unittest

from swing_trading.candidate_events591 import inspect_trigger593, _conflicts595
from swing_trading.candidate_inventory589 import VariantKey589
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_candidate_origin591 import fixture591


class CandidateConflict595Tests(unittest.TestCase):
    def test_same_frame_and_cross_frame_conflict(self):
        d,b=fixture591()
        t=inspect_trigger593(d,b)
        k=VariantKey589("S6",Strategy.SHORT,"S6/BASE")
        s=replace(b,private_variant=replace(b.private_variant,key=k))
        # Isolated paired diagnostic fixture, not a synthetic sell detector pass.
        r=_conflicts595((b,s),(t,replace(t,key=k)))
        self.assertEqual(r[0].reason,"SAME_FRAME_CONFLICT_NO_TRADE")
        self.assertEqual(r[0].decision,"NO_TRADE")
        self.assertEqual(_conflicts595((b,s),())[0].reason,"SAME_FRAME_TIMING_UNRESOLVED_NO_TRADE")
        other=Timeframe.D1 if b.rf_frame is not Timeframe.D1 else Timeframe.H1
        self.assertEqual(_conflicts595((b,replace(s,rf_frame=other)),())[0].reason,"CROSS_FRAME_WATCH_BOTH_PRESERVED")
        self.assertEqual(_conflicts595((b,replace(s,rf_frame=None)),())[0].reason,"FRAME_UNRESOLVED_NO_TRADE")

    def test_strategy_and_incomplete_independence(self):
        d,b=fixture591()
        k=VariantKey589("S6",Strategy.SWING,"S6/BASE")
        s=replace(b,private_variant=replace(b.private_variant,key=k))
        self.assertEqual(_conflicts595((b,s),()),())
        k=replace(k,strategy=Strategy.SHORT)
        s=replace(s,private_variant=replace(s.private_variant,key=k),completed_phases=())
        self.assertEqual(_conflicts595((b,s),()),())
