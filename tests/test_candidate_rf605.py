"""§605 S3 explicit micro-break versus objective TP confirmation."""
import unittest

from swing_trading.s3_holdings465 import S3StrictPlan466
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from test_s3_holdings465 import setup,TP,MICRO
from test_candidate_rf599 import check599


class CandidateRF605Tests(unittest.TestCase):
    def test_s3_distinct_confirmation_variants(self):
        for strategy in Strategy:
            for variant,tf in ((TP,Timeframe.M15),(MICRO,Timeframe.M15),(MICRO,Timeframe.H1)):
                d,p=setup(variant,strategy,tf)
                g=p.geometry
                index=g.confirmation.target_index if variant==TP else g.rf.target_index
                t,_=check599(self,d,"S3",strategy,variant,S3StrictPlan466(p),tf,index)
                if variant==TP:
                    self.assertEqual(t.event_id,g.confirmation.source_event_id)
                    self.assertNotEqual(t.event_id,g.event.early.source_event_id)
                    self.assertEqual(t.private_bar.verified_at_utc,g.confirmation.event_known_at_utc)
