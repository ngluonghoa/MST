"""§603 S1 exact price witness and independent major-cycle confirmation."""
import unittest

from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_s1_strict447 import full,FAILED,CHOCH,MAJOR
from test_candidate_rf599 import check599


class CandidateRF603Tests(unittest.TestCase):
    def test_s1_early_variants_major_and_both_strategies(self):
        for strategy in Strategy:
            for early in (FAILED,CHOCH):
                for major in (False,True):
                    d,p=full(strategy=strategy,early=early,major=major)
                    t,_=check599(self,d,"S1",strategy,MAJOR if major else early,p,
                                 Timeframe.D1,p.rf.target_index)
                    if major:
                        self.assertEqual(t.private_confirmation_bar,d.snapshots_for(Timeframe.W1)[p.major.target_index].selected)
                        self.assertGreaterEqual(t.private_confirmation_bar.market_bar_key.bar_start_utc,t.private_bar.verified_at_utc)
                    else:
                        self.assertIsNone(t.private_confirmation_bar)
