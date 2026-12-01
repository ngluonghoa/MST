"""§604 S2 exact micro-low confirmation and strict holdings prerequisite."""
from dataclasses import replace
import unittest

from swing_trading.candidate_events591 import inspect_trigger593
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_s2_strict453 import full
from test_candidate_rf599 import check599,evidence599


class CandidateRF604Tests(unittest.TestCase):
    def test_s2_both_frames_and_strategies(self):
        for strategy in Strategy:
            for tf in (Timeframe.M15,Timeframe.H1):
                d,p=full(tf,strategy)
                check599(self,d,"S2",strategy,"S2/BASE",p,tf,p.rf.target_index)
                e=evidence599(d,"S2",strategy,"S2/BASE",replace(p,rf=replace(p.rf,holdings=None)))
                self.assertFalse(e.complete)
                self.assertIsNone(inspect_trigger593(d,e))
