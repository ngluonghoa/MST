"""§600 B3 exact confirmation, not later execution or early event."""
import unittest

from swing_trading.b3_strict537 import B3StrictPlan537
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_b3_portfolio536 import model536
from test_candidate_rf599 import check599


class CandidateRF600Tests(unittest.TestCase):
    def test_both_branches_frames_strategies(self):
        for strategy in Strategy:
            for tf in (Timeframe.H1,Timeframe.D1):
                for variant in ("B3/E_BOS_UP","B3/E_FALSE_BREAK"):
                    d,p=model536(tf,strategy,variant)
                    g=p.prior.prior.prior.prior.prior.prior
                    t,_=check599(self,d,"B3",strategy,variant,B3StrictPlan537(p),tf,g.target_index)
                    self.assertEqual(t.event_id,g.event_id)
                    self.assertEqual(t.private_bar.verified_at_utc,g.event_known_at_utc)
                    self.assertIsNone(t.private_confirmation_bar)
