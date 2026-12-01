"""§611 exact B2 strict RF snapshot and target provenance."""
import unittest
from swing_trading.b2_strict526 import B2StrictPlan526
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_candidate_rf599 import check599
from test_b2_portfolio525 import model525


class CandidateRF611Tests(unittest.TestCase):
    def test_exact_snapshot_and_plan_target(self):
        for tf in (Timeframe.H1,Timeframe.M15):
            for strategy in Strategy:
                d,p=model525(tf,strategy)
                g=p.prior.prior.prior.prior.prior.prior
                check599(self,d,"B2",strategy,"B2/BASE",B2StrictPlan526(p),g.timeframe,g.target_index)
