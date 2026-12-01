"""§613 exact B5 strict RF snapshot and target provenance."""
import unittest
from swing_trading.b5_strict561 import B5StrictPlan561
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_candidate_rf599 import check599
from test_b5_portfolio560 import fixture560


class CandidateRF613Tests(unittest.TestCase):
    def test_exact_snapshot_and_plan_target(self):
        for strategy in Strategy:
            d,p=fixture560(strategy)
            g=p.prior.prior.prior.prior.prior.prior.prior
            check599(self,d,"B5",strategy,"B5/E_RECLAIM",B5StrictPlan561(p),g.timeframe,g.target_index)
