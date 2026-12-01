"""§555 fictional B5 net risk at independent RF volume evidence."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D, localcontext
import unittest

from swing_trading.b2_context516 import B2PivotPolicy516
from swing_trading.b4_risk542 import B4RiskTerms542
from swing_trading.b5_risk555 import B5RiskPlan555, _validate555
from swing_trading.causal_structure_geometry import TiePolicy
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b5_volume554 import fixture554
from test_b5_support552 import rf552
from test_causal_indicators import snap
from test_s2_rally449 import alter


def fixture555(strategy=Strategy.SHORT, *, failed=False, min_rr=D(1), buffer=D(0), resistance=D(40)):
    inputs,p=fixture554(failed=failed)
    daily=inputs.snapshots_for(Timeframe.D1)
    daily=daily[:5]+(snap(replace(daily[5].selected,high=resistance)),)+daily[6:]
    inputs=alter(inputs,Timeframe.D1,daily)
    target=inputs.snapshots_for(p.timeframe)[p.target_index].selected
    terms=B4RiskTerms542(strategy,"fictional-b5-risk",target.market_bar_key.bar_start_utc,
        0,len(daily),buffer,D(0),D(0),D(0),D(0),D(0),min_rr)
    return inputs,B5RiskPlan555(p,terms,0,5,B2PivotPolicy516(1,1,TiePolicy.STRICT_V1))


class B5Risk555Tests(unittest.TestCase):
    def test_variants_strategies_and_net_geometry(self):
        for failed,variant in ((False,"B5/E_RECLAIM"),(True,"B5/E_FAILED_BREAK")):
            for strategy in Strategy:
                inputs,p=fixture555(strategy,failed=failed)
                r,s=rf552(inputs,p,variant,strategy)
                self.assertIs(r.state,RangeState385.MATCH,r.reason)
                self.assertEqual((r.private_reference,r.private_stop,r.private_target),(D(22),D(15),D(40)))
                self.assertEqual((r.private_net_risk,r.private_net_reward),(D(7),D(18)))
                self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_explicit_threshold_and_geometry(self):
        for kw,state in ((dict(min_rr=None),RangeState385.DISTANCE),
                         (dict(min_rr=D(10)),RangeState385.NONMATCH),
                         (dict(buffer=D(100)),RangeState385.NONMATCH),
                         (dict(resistance=D(20)),RangeState385.NONMATCH)):
            inputs,p=fixture555(**kw)
            self.assertIs(rf552(inputs,p)[0].state,state)

    def test_costs_and_causality(self):
        inputs,p=fixture555()
        q=replace(p,terms=replace(p.terms,buy_fee_rate=D(".01"),sell_tax_rate=D(".01")))
        r,_=rf552(inputs,q)
        self.assertIs(r.state,RangeState385.MATCH)
        with localcontext() as ctx:
            ctx.prec=50
            self.assertEqual(r.private_net_risk,D(22)*D("1.01")-D(15)*D(".99"))
        for terms in (replace(p.terms,strategy=Strategy.SWING),
                      replace(p.terms,known_at_utc=p.terms.known_at_utc+timedelta(seconds=1))):
            self.assertIs(rf552(inputs,replace(p,terms=terms))[0].state,RangeState385.BLOCKED)

    def test_missing_and_invalid_plan(self):
        inputs,p=fixture555()
        for q in (replace(p,prior=None),replace(p,resistance_index=True),
                  replace(p,terms=replace(p.terms,buy_fee_rate=D(1))),
                  replace(p,terms=replace(p.terms,atr_start=p.terms.atr_stop-1)),
                  replace(p,terms=replace(p.terms,candidate_min_net_rr=D(0)))):
            with self.assertRaises(ValueError):
                _validate555(q)
        self.assertIs(rf552(inputs,replace(p,prior=replace(p.prior,event_id="wrong")))[0].state,RangeState385.BLOCKED)
