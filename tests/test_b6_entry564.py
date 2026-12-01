"""§564 B6 cost-adjusted maximum entry and no-chase synthetic boundaries."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b4_entry543 import B4EntryTerms543
from swing_trading.b6_entry564 import B6EntryPlan564, _validate564
from swing_trading.contracts import Strategy
from swing_trading.range_baseline_preview385 import RangeState385
from test_b6_risk563 import fixture563
from test_b6_volume562 import rf562


def fixture564(*,compression=False,strategy=Strategy.SHORT,extension=D(10)):
    data,r,variant=fixture563(compression=compression,strategy=strategy)
    e=B4EntryTerms543("fictional-entry-policy",r.terms.known_at_utc,extension)
    return data,B6EntryPlan564(r,e),variant


class B6Entry564Tests(unittest.TestCase):
    def test_both_variants_and_strategies(self):
        for compression in (False,True):
            for strategy in Strategy:
                data,p,variant=fixture564(compression=compression,strategy=strategy)
                proof,safe=rf562(data,p,variant,strategy)
                self.assertIs(proof.state,RangeState385.MATCH,proof.reason)
                self.assertEqual(proof.private_pivot,D(110))
                self.assertEqual(proof.private_max_entry,min(proof.private_no_chase_cap,proof.private_rr_cap))
                self.assertFalse(safe["phases"][-1]["action_eligible"])

    def test_no_default_and_chase_rejected(self):
        for extension,state in ((None,RangeState385.DISTANCE),(D(0),RangeState385.NONMATCH)):
            data,p,variant=fixture564(extension=extension)
            self.assertIs(rf562(data,p,variant)[0].state,state)

    def test_late_policy_and_failed_risk(self):
        data,p,variant=fixture564()
        for q in (replace(p,terms=replace(p.terms,known_at_utc=p.terms.known_at_utc+timedelta(seconds=1))),
                  replace(p,prior=replace(p.prior,terms=replace(p.prior.terms,candidate_min_net_rr=D(100))))):
            self.assertIs(rf562(data,q,variant)[0].state,RangeState385.BLOCKED)

    def test_invalid_explicit_terms(self):
        _,p,_=fixture564()
        for q in (replace(p,prior=None),replace(p,terms=replace(p.terms,policy_version="")),
                  replace(p,terms=replace(p.terms,candidate_max_extension_atr=D(-1)))):
            with self.assertRaises(ValueError):
                _validate564(q)
