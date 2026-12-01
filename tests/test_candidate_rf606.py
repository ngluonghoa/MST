"""§606 S5 trigger is the later M15 micro-low break, not prior BOS_DOWN."""
import unittest

from swing_trading.s5_holdings477 import S5StrictPlan478
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_s5_holdings477 import fixture
from test_candidate_rf599 import check599


class CandidateRF606Tests(unittest.TestCase):
    def test_s5_both_origin_frames_and_strategies(self):
        for strategy in Strategy:
            for tf in (Timeframe.H1,Timeframe.D1):
                d,p=fixture(tf,strategy)
                g=p.geometry
                t,_=check599(self,d,"S5",strategy,"S5/BASE",S5StrictPlan478(p),
                             Timeframe.M15,g.target_index)
                self.assertNotEqual(t.event_id,g.early.rally.context.event_id)
