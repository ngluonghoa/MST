"""§593 exact RF candle identity from the evaluated plan."""
from dataclasses import replace
import unittest

from swing_trading.candidate_events591 import inspect_origin591, inspect_trigger593
from swing_trading.candidate_inventory589 import evidence590
from swing_trading.market_data import Timeframe
from swing_trading.contracts import Strategy
from test_candidate_origin591 import fixture591


class CandidateTrigger593Tests(unittest.TestCase):
    def test_distinct_origin_and_confirmed_bar(self):
        for z, frame in (("B4",Timeframe.H1),("B5",Timeframe.M15)):
            for strategy in Strategy:
                d,e=fixture591(z,strategy)
                q=inspect_trigger593(d,e)
                self.assertIsNotNone(q)
                self.assertIn(q.event_id,q.private_bar.source_event_ids)
                self.assertIs(e.rf_frame,frame)
                self.assertIs(q.private_bar.market_bar_key.timeframe,e.rf_frame)
                self.assertLessEqual(q.private_bar.verified_at_utc,d.as_of_utc)
                self.assertNotEqual(q.event_id,inspect_origin591(d,e).event_id)
                # The B5 H1 support/volume witness must not replace the M15 price trigger.
                wrong=Timeframe.D1 if z=="B4" else Timeframe.H1
                self.assertIsNone(inspect_trigger593(d,replace(e,rf_frame=wrong)))

    def test_strict_trigger_scope_required(self):
        for z in ("B4","B5"):
            _,e=fixture591(z)
            row=e.private_variant
            self.assertIsNone(evidence590(replace(row,private_request=None)).rf_frame)
            req=row.private_request
            other=Strategy.SWING if req.strategy is Strategy.SHORT else Strategy.SHORT
            self.assertIsNone(evidence590(replace(row,private_request=replace(req,strategy=other))).rf_frame)

    def test_missing_request_or_clock_does_not_bind(self):
        d,e=fixture591()
        for q in (replace(e,completed_phases=()),
                  replace(e,private_variant=replace(e.private_variant,private_request=None)),
                  replace(e,rf_frame=None)):
            self.assertIsNone(inspect_trigger593(d,q))
        empty=replace(d,buckets=tuple((f,()) for f,_ in d.buckets))
        self.assertIsNone(inspect_trigger593(empty,e))
