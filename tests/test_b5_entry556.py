"""§556 fictional B5 no-chase and max-entry boundary; no action."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b4_entry543 import B4EntryTerms543
from swing_trading.b5_entry556 import B5EntryPlan556, _validate556
from swing_trading.contracts import Strategy
from swing_trading.range_baseline_preview385 import RangeState385
from test_b5_risk555 import fixture555
from test_b5_support552 import rf552


def fixture556(strategy=Strategy.SHORT,*,failed=False,extension=D(10)):
    inputs,p=fixture555(strategy,failed=failed)
    return inputs,B5EntryPlan556(p,B4EntryTerms543("fictional-b5-entry",
        p.terms.known_at_utc,extension))


class B5Entry556Tests(unittest.TestCase):
    def test_variants_strategies_and_rr_cap(self):
        for failed,variant in ((False,"B5/E_RECLAIM"),(True,"B5/E_FAILED_BREAK")):
            for strategy in Strategy:
                inputs,p=fixture556(strategy,failed=failed)
                r,s=rf552(inputs,p,variant,strategy)
                self.assertIs(r.state,RangeState385.MATCH,r.reason)
                self.assertEqual((r.private_pivot,r.private_rr_cap,r.private_max_entry),(D(20),D("27.5"),D("27.5")))
                self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_no_default_and_no_chase(self):
        for extension,state in ((None,RangeState385.DISTANCE),(D(0),RangeState385.NONMATCH)):
            inputs,p=fixture556(extension=extension)
            self.assertIs(rf552(inputs,p)[0].state,state)

    def test_late_policy_and_failed_prior(self):
        inputs,p=fixture556()
        q=replace(p,terms=replace(p.terms,known_at_utc=p.terms.known_at_utc+timedelta(seconds=1)))
        self.assertIs(rf552(inputs,q)[0].state,RangeState385.BLOCKED)
        q=replace(p,prior=replace(p.prior,terms=replace(p.prior.terms,candidate_min_net_rr=D(10))))
        self.assertIs(rf552(inputs,q)[0].state,RangeState385.BLOCKED)

    def test_invalid_configuration(self):
        inputs,p=fixture556()
        for q in (replace(p,prior=None),replace(p,terms=replace(p.terms,policy_version=" ")),
                  replace(p,terms=replace(p.terms,candidate_max_extension_atr=D(-1))),
                  replace(p,terms=replace(p.terms,known_at_utc=p.terms.known_at_utc.replace(tzinfo=None)))):
            with self.assertRaises(ValueError):
                _validate556(q)
