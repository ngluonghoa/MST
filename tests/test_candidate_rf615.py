"""§615 exact S4 strict RF snapshot and target provenance."""
import unittest
from swing_trading.s4_holdings471 import S4StrictPlan472
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_candidate_rf599 import check599
from test_s4_holdings471 import fixture
from test_s4_rejection467 import VARIANTS


class CandidateRF615Tests(unittest.TestCase):
    def test_exact_snapshot_and_plan_target(self):
        for strategy in Strategy:
            for variant in VARIANTS:
                for tf in (Timeframe.H1,Timeframe.D1):
                    d,p=fixture(variant,tf,strategy)
                    g=p.geometry
                    check599(self,d,"S4",strategy,variant,S4StrictPlan472(p),g.timeframe,g.target_index)
