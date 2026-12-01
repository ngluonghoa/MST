"""§612 exact B4 strict RF snapshot and target provenance."""
import unittest
from swing_trading.b4_strict548 import B4StrictPlan548
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_candidate_rf599 import check599
from test_b4_portfolio547 import fixture547


class CandidateRF612Tests(unittest.TestCase):
    def test_exact_snapshot_and_plan_target(self):
        for strategy in Strategy:
            d,p=fixture547(strategy)
            g=p.prior.prior.prior.prior.prior.prior
            check599(self,d,"B4",strategy,"B4/BASE",B4StrictPlan548(p),g.timeframe,g.target_index)
