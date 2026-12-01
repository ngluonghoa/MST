"""§582 explicit max entry with no default threshold."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b4_entry543 import B4EntryTerms543
from swing_trading.b8_causal_execution579 import B8EntryPlan582, inspect_b8_entry582_preview
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b8_risk581 import fixture581


def fixture582(tf=Timeframe.D1,strategy=Strategy.SHORT,tod=False):
    d,p,v=fixture581(tf,strategy,tod)
    return d,B8EntryPlan582(p,B4EntryTerms543("fixture-entry",p.terms.known_at_utc,D(".7"))),v


def result582(d,p,v,strategy=Strategy.SHORT):
    return inspect_b8_entry582_preview(d,strategy=strategy,variant_id=v,plan=p).assessments[-1][1]


class B8Entry582Tests(unittest.TestCase):
    def test_max_entry(self):
        for tf in (Timeframe.D1,Timeframe.H1):
            d,p,v=fixture582(tf)
            r=result582(d,p,v)
            self.assertIs(r.state,RangeState385.MATCH,r.reason)
            self.assertEqual(r.private_max_entry,min(r.private_atr_cap,r.private_rr_cap))

    def test_no_chase_missing_and_late(self):
        d,p,v=fixture582()
        for kw,state in ((dict(candidate_max_extension_atr=D(0)),RangeState385.NONMATCH),
                         (dict(candidate_max_extension_atr=None),RangeState385.DISTANCE),
                         (dict(known_at_utc=p.terms.known_at_utc+timedelta(seconds=1)),RangeState385.BLOCKED)):
            self.assertIs(result582(d,replace(p,terms=replace(p.terms,**kw)),v).state,state)
