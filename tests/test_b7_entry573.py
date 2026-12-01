"""§573 fictional B7 explicit max entry and no-chase."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b4_entry543 import B4EntryTerms543
from swing_trading.b7_entry573 import B7EntryPlan573,_validate573
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b7_risk572 import fixture572
from test_b7_bound570 import rf570


def fixture573(*,choch=False,tf=Timeframe.M15,strategy=Strategy.SHORT,extension=D(10)):
    data,r,v=fixture572(choch=choch,tf=tf,strategy=strategy)
    e=B4EntryTerms543("fictional-b7-entry",r.terms.known_at_utc,extension)
    return data,B7EntryPlan573(r,e),v


class B7Entry573Tests(unittest.TestCase):
    def test_both_variants_strategies_frames(self):
        for choch in (False,True):
            for tf in (Timeframe.M15,Timeframe.H1):
                for strategy in Strategy:
                    data,p,v=fixture573(choch=choch,tf=tf,strategy=strategy)
                    r,s=rf570(data,p,v,strategy)
                    self.assertIs(r.state,RangeState385.MATCH,r.reason)
                    self.assertEqual(r.private_pivot,D(12))
                    self.assertEqual(r.private_max_entry,min(r.private_no_chase_cap,r.private_rr_cap))
                    self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_no_default_or_chase(self):
        for k,state in ((None,RangeState385.DISTANCE),(D(0),RangeState385.NONMATCH)):
            data,p,v=fixture573(extension=k)
            self.assertIs(rf570(data,p,v)[0].state,state)

    def test_prior_risk_and_late_policy(self):
        data,p,v=fixture573()
        for q in (replace(p,terms=replace(p.terms,known_at_utc=data.as_of_utc)),
                  replace(p,prior=replace(p.prior,terms=replace(p.prior.terms,candidate_min_net_rr=D(100))))):
            self.assertIs(rf570(data,q,v)[0].state,RangeState385.BLOCKED)

    def test_invalid_config_and_incomplete_geometry(self):
        from swing_trading.b7_entry573 import _caps573
        data,p,v=fixture573()
        r,_=rf570(data,p,v)
        risk=r.private_prior
        for field in ("private_reference","private_stop","private_target","private_atr",
                      "private_upper_pivot","private_entry_factor","private_exit_factor"):
            self.assertIs(_caps573(p,replace(risk,**{field:None})).state,RangeState385.BLOCKED)
        for q in (replace(p,prior=None),replace(p,terms=replace(p.terms,candidate_max_extension_atr=D(-1))),
                  replace(p,terms=replace(p.terms,known_at_utc=p.terms.known_at_utc.replace(tzinfo=None)))):
            with self.assertRaises(ValueError):
                _validate573(q)
