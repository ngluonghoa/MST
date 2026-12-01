"""§557 fictional later B5 raw session candidate; never a fill."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b5_session557 import B5SessionPlan557, _validate557
from swing_trading.b8_price_band426 import B8PriceBand426
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b4_confirm541 import bar541
from test_b5_entry556 import fixture556
from test_b5_support552 import rf552
from test_s2_rally449 import alter


def fixture557(strategy=Strategy.SHORT, *, failed=False, close=D(24), low=D(16), extra=False, daily_close=None):
    inputs,p = fixture556(strategy,failed=failed)
    v = p.prior.prior
    known = v.event_known_at_utc
    start = known
    if daily_close is not None:
        daily = inputs.snapshots_for(Timeframe.D1)
        b = bar541(55790,Timeframe.D1,known+timedelta(minutes=1),daily_close,D(30),D(16))
        inputs = alter(inputs,Timeframe.D1,daily+(b,))
        start = b.selected.verified_at_utc
    rows = inputs.snapshots_for(v.timeframe)
    added = tuple(bar541(55700+i,v.timeframe,start+timedelta(minutes=75*(i+1)),close,D(30),low)
                  for i in range(2 if extra else 1))
    key = added[-1].market_bar_key
    band = B8PriceBand426(key.instrument_id,key.exchange,key.calendar_version,key.session_period_id,
                          "fictional-b5-band",known,D(10),D(50),D(1))
    return alter(inputs,v.timeframe,rows+added),B5SessionPlan557(p,len(rows)+len(added)-1,
        len(inputs.snapshots_for(Timeframe.D1)),band)


class B5Session557Tests(unittest.TestCase):
    def test_variants_strategies_and_later_risk(self):
        for failed,variant in ((False,"B5/E_RECLAIM"),(True,"B5/E_FAILED_BREAK")):
            for strategy in Strategy:
                inputs,p = fixture557(strategy,failed=failed)
                r,s = rf552(inputs,p,variant,strategy)
                self.assertIs(r.state,RangeState385.MATCH,r.reason)
                self.assertEqual(r.private_candidate.close,D(24))
                self.assertEqual((r.private_risk.private_net_risk,r.private_risk.private_net_reward),(D(9),D(16)))
                self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_cap_micro_pivot_and_stop(self):
        for kw in (dict(close=D(28)),dict(close=D(20)),dict(low=D(15))):
            inputs,p = fixture557(**kw)
            self.assertIs(rf552(inputs,p)[0].state,RangeState385.NONMATCH)

    def test_first_later_and_missing(self):
        inputs,p = fixture557(extra=True)
        self.assertIs(rf552(inputs,p)[0].state,RangeState385.BLOCKED)
        inputs,p = fixture557()
        self.assertIs(rf552(inputs,replace(p,target_index=p.target_index+1))[0].state,RangeState385.MISSING)

    def test_daily_tail_and_omission(self):
        for close,state in ((D(14),RangeState385.NONMATCH),(D(24),RangeState385.MATCH)):
            inputs,p = fixture557(daily_close=close)
            self.assertIs(rf552(inputs,p)[0].state,state)
            self.assertIs(rf552(inputs,replace(p,d1_stop=p.d1_stop-1))[0].state,RangeState385.BLOCKED)

    def test_band_scope_clock_and_exact_plan(self):
        inputs,p = fixture557()
        for b in (replace(p.band,session_period_id="wrong"),replace(p.band,tick=D(5)),
                  replace(p.band,known_at_utc=inputs.as_of_utc)):
            self.assertIs(rf552(inputs,replace(p,band=b))[0].state,RangeState385.BLOCKED)
        for q in (replace(p,prior=None),replace(p,target_index=True),replace(p,d1_stop=True)):
            with self.assertRaises(ValueError):
                _validate557(q)
