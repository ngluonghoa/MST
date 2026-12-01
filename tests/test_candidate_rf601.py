"""§601 B6 distance-only early evidence is not a confirmed trigger."""
import unittest

from swing_trading.b6_strict569 import B6StrictPlan569
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_b6_strict569 import with_trend569, compression_trend569
from test_candidate_rf599 import check599


class CandidateRF601Tests(unittest.TestCase):
    def test_contraction_and_compression_both_strategies(self):
        for strategy in Strategy:
            for fixture in (with_trend569,compression_trend569):
                d,p,v=fixture(strategy)
                volume=p.prior.prior.prior.prior.prior.prior
                t,e=check599(self,d,"B6",strategy,v,B6StrictPlan569(p),
                             Timeframe.D1,volume.prior.rf.breakout_index)
                self.assertEqual(t.event_id,volume.event_id)
                self.assertEqual(t.private_bar.verified_at_utc,volume.event_known_at_utc)
                self.assertEqual(e.private_variant.private_row.private_preview.assessments[2][1].state.value,
                                 "CAUSAL_DISTANCE_UNCALIBRATED")
