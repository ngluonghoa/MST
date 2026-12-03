from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
import unittest
from swing_trading.synthetic_attribution799 import mark_lags807
from test_synthetic_roundtrip781 import marks781


class Lag807Tests(unittest.TestCase):
    def test_exact_fractional_age_and_knowledge_latency(self):
        e = marks781()
        self.assertTrue(all(r.event_age_seconds==r.knowledge_latency_seconds==0 for r in mark_lags807(e)))
        i = next(i for i,o in enumerate(e.observations) if o.marks)
        o = e.observations[i]
        m = o.marks[0]
        changed = replace(m,event_utc=m.event_utc-timedelta(microseconds=250000))
        o = replace(o,marks=(changed,*o.marks[1:]),max_age_seconds=1)
        e = replace(e,observations=e.observations[:i]+(o,)+e.observations[i+1:])
        r = next(x for x in mark_lags807(e) if x.ordinal==i and x.revision==m.revision
                 and (x.instrument_id,x.venue)==(m.instrument_id,m.venue))
        self.assertEqual(r.event_age_seconds,Fraction(1,4))
        self.assertEqual(r.knowledge_latency_seconds,Fraction(1,4))
