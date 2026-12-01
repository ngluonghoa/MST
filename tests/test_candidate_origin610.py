"""§610 S7 exact prior breakdown witness, separate from later RF."""
from dataclasses import replace
from datetime import timedelta
import unittest

from swing_trading.candidate_events591 import inspect_origin591, inspect_trigger593
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.s7_holdings490 import S7StrictPlan491
from test_candidate_rf599 import evidence599
from test_s7_holdings490 import fixture


class CandidateOrigin610Tests(unittest.TestCase):
    def test_exact_prior_breakdown_both_strategies_and_frames(self):
        for strategy in Strategy:
            for frame in (Timeframe.D1,Timeframe.H1):
                d,p=fixture(frame,strategy)
                e=evidence599(d,"S7",strategy,"S7/F_MICRO_BREAK",S7StrictPlan491(p))
                self.assertTrue(e.complete)
                ctx=p.geometry.early.retest.breakdown
                w=inspect_origin591(d,e)
                self.assertIsNotNone(w)
                self.assertEqual(w.kind,"BEARISH_BREAKDOWN")
                self.assertEqual(w.event_id,ctx.event_id)
                self.assertEqual(w.private_bar,d.snapshots_for(frame)[ctx.target_index].selected)
                self.assertNotEqual(w.event_id,inspect_trigger593(d,e).event_id)
                self.assertIsNone(inspect_origin591(d,replace(e,completed_phases=())))
                self.assertIsNone(inspect_origin591(replace(d,as_of_utc=d.as_of_utc+timedelta(seconds=1)),e))
                self.assertIsNone(inspect_origin591(d,replace(e,private_variant=replace(e.private_variant,private_request=None))))
