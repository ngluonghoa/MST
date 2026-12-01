"""§614 exact B8 strict RF snapshot and target provenance."""
import unittest
from swing_trading.b8_causal_execution579 import B8StrictPlan588
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_candidate_rf599 import check599
from test_b8_portfolio587 import fixture587


class CandidateRF614Tests(unittest.TestCase):
    def test_exact_snapshot_and_plan_target(self):
        for tf in (Timeframe.H1,Timeframe.D1):
            for strategy in Strategy:
                for tod in (False,True):
                    d,p,v=fixture587(tf,strategy,tod)
                    rf=p.prior.prior.prior.prior.prior.prior.prior.prior.prior.rf
                    check599(self,d,"B8",strategy,v,B8StrictPlan588(p),rf.timeframe,rf.breakout_index)
