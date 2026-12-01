"""§616 exact S6 strict RF snapshot and target provenance."""
import unittest
from swing_trading.s6_holdings484 import S6StrictPlan485
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_candidate_rf599 import check599
from test_s6_holdings484 import fixture


class CandidateRF616Tests(unittest.TestCase):
    def test_exact_snapshot_and_plan_target(self):
        for strategy in Strategy:
            for tf in (Timeframe.H1,Timeframe.D1):
                d,p=fixture(tf,strategy)
                g=p.geometry.geometry
                check599(self,d,"S6",strategy,"S6/BASE",S6StrictPlan485(p),g.timeframe,g.target_index)
