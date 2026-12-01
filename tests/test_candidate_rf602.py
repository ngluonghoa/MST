"""§602 B7 SHORT-only exact rebound witness; SWING remains diagnostic."""
import unittest

from swing_trading.b7_strict578 import B7StrictPlan578
from swing_trading.candidate_events591 import inspect_trigger593
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_b7_portfolio577 import fixture577
from test_candidate_rf599 import check599,evidence599


class CandidateRF602Tests(unittest.TestCase):
    def test_exact_frames_variants_and_independent_strategy(self):
        for tf in (Timeframe.H1,Timeframe.M15):
            for choch in (False,True):
                d,p,v=fixture577(choch=choch,tf=tf)
                bound=p.prior.prior.prior.prior.prior.prior.prior
                t,_=check599(self,d,"B7",Strategy.SHORT,v,B7StrictPlan578(p),
                             tf,bound.prior.rf.breakout_index)
                self.assertEqual(t.event_id,bound.rf_event_id)
                d,p,v=fixture577(choch=choch,tf=tf,strategy=Strategy.SWING)
                e=evidence599(d,"B7",Strategy.SWING,v,B7StrictPlan578(p))
                self.assertFalse(e.complete)
                self.assertIsNone(inspect_trigger593(d,e))
