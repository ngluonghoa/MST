"""§593 exact RF candle identity from the evaluated plan."""
from dataclasses import replace
import unittest

from swing_trading.candidate_events591 import inspect_trigger593
from swing_trading.contracts import Strategy
from test_candidate_origin591 import fixture591


class CandidateTrigger593Tests(unittest.TestCase):
    def test_distinct_origin_and_confirmed_bar(self):
        for z in ("B4","B5"):
            d,e=fixture591(z)
            q=inspect_trigger593(d,e)
            self.assertIsNotNone(q)
            self.assertIn(q.event_id,q.private_bar.source_event_ids)
            self.assertIs(q.private_bar.market_bar_key.timeframe,e.rf_frame)
            self.assertLessEqual(q.private_bar.verified_at_utc,d.as_of_utc)

    def test_missing_request_or_clock_does_not_bind(self):
        d,e=fixture591()
        for q in (replace(e,completed_phases=()),
                  replace(e,private_variant=replace(e.private_variant,private_request=None)),
                  replace(e,rf_frame=None)):
            self.assertIsNone(inspect_trigger593(d,q))
        empty=replace(d,buckets=tuple((f,()) for f,_ in d.buckets))
        self.assertIsNone(inspect_trigger593(empty,e))
