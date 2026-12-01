"""§607 exact S7 micro-break; no inferred continuation qualification."""
import unittest

from swing_trading.s7_holdings490 import S7StrictPlan491
from swing_trading.candidate_events591 import inspect_trigger593
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_s7_holdings490 import fixture
from test_candidate_rf599 import check599,evidence599


class CandidateRF607Tests(unittest.TestCase):
    def test_s7_exact_confirmation_not_origin(self):
        for strategy in Strategy:
            for tf in (Timeframe.H1,Timeframe.D1):
                d,p=fixture(tf,strategy)
                g=p.geometry
                t,_=check599(self,d,"S7",strategy,"S7/F_MICRO_BREAK",S7StrictPlan491(p),
                             g.timeframe,g.target_index)
                self.assertNotEqual(t.event_id,g.early.retest.breakdown.event_id)
                e=evidence599(d,"S7",strategy,"S7/F_CONTINUATION",S7StrictPlan491(p))
                self.assertFalse(e.complete)
                self.assertIsNone(inspect_trigger593(d,e))
