"""§544 fictional B4 later raw session, structural invalidation, no fill."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b4_session544 import B4SessionPlan544
from swing_trading.b8_price_band426 import B8PriceBand426
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b4_confirm541 import bar541
from test_b4_entry543 import fixture543
from test_b4_risk542 import risk542
from test_s2_rally449 import alter


def fixture544(strategy=Strategy.SHORT, *, close=D(27), low=D(19), extra=False, extension=D(100), daily_close=None):
    inputs,p = fixture543(strategy,extension=extension,k=D(2))
    g=p.prior.prior
    known=g.event_known_at_utc
    start=known
    if daily_close is not None:
        daily=inputs.snapshots_for(Timeframe.D1)
        b=bar541(5448,Timeframe.D1,known+timedelta(minutes=1),daily_close,D(30))
        inputs=alter(inputs,Timeframe.D1,daily+(b,))
        start=b.selected.verified_at_utc
    rows=inputs.snapshots_for(g.timeframe)
    added=tuple(bar541(5440+i,g.timeframe,start+timedelta(minutes=75*(i+1)),close,D(30),low)
                for i in range(2 if extra else 1))
    key=added[-1].market_bar_key
    band=B8PriceBand426(key.instrument_id,key.exchange,key.calendar_version,key.session_period_id,
                        "fictional-band-v1",known,D(10),D(50),D(1))
    return alter(inputs,g.timeframe,rows+added),B4SessionPlan544(p,len(rows)+len(added)-1,
        len(inputs.snapshots_for(Timeframe.D1)),band)


class B4Session544Tests(unittest.TestCase):
    def test_both_strategies_and_later_rr(self):
        for strategy in Strategy:
            inputs,p=fixture544(strategy)
            r,s=risk542(inputs,p,strategy)
            self.assertIs(r.state,RangeState385.MATCH,r.reason)
            self.assertEqual(r.private_candidate.close,D(27))
            self.assertEqual(r.private_risk.private_net_rr,D(2))
            self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_cap_pivot_and_stop(self):
        for kw in (dict(close=D(28)),dict(close=D(26)),dict(low=D(18))):
            inputs,p=fixture544(**kw)
            self.assertIs(risk542(inputs,p)[0].state,RangeState385.NONMATCH)

    def test_first_later_and_missing(self):
        inputs,p=fixture544(extra=True)
        self.assertIs(risk542(inputs,p)[0].state,RangeState385.BLOCKED)
        inputs,p=fixture544()
        self.assertIs(risk542(inputs,replace(p,target_index=p.target_index+1))[0].state,RangeState385.MISSING)

    def test_daily_tail_and_omission(self):
        for close,state in ((D(17),RangeState385.NONMATCH),(D(27),RangeState385.MATCH)):
            inputs,p=fixture544(daily_close=close)
            self.assertIs(risk542(inputs,p)[0].state,state)
            self.assertIs(risk542(inputs,replace(p,d1_stop=p.d1_stop-1))[0].state,RangeState385.BLOCKED)

    def test_band_scope_and_clock(self):
        inputs,p=fixture544()
        for b in (replace(p.band,session_period_id="wrong"),replace(p.band,tick=D(2)),
                  replace(p.band,known_at_utc=inputs.as_of_utc)):
            self.assertIs(risk542(inputs,replace(p,band=b))[0].state,RangeState385.BLOCKED)

    def test_unresolved_session_inputs_and_policy(self):
        from unittest.mock import patch
        from swing_trading.b4_session544 import _validate544, _session544, _intact544, _grid544
        inputs,p=fixture544()
        result=risk542(inputs,p)[0]
        entry=result.private_prior
        target=result.private_candidate
        for invalid in (replace(p,prior=None),replace(p,target_index=True),
                        replace(p,d1_stop=True),replace(p,d1_stop=0)):
            with self.assertRaises(ValueError):
                _validate544(invalid)
        self.assertEqual(_session544(inputs,p,replace(entry,state=RangeState385.BLOCKED)).reason,
                         "RF_MAX_ENTRY_NOT_MATCHED")
        with patch("swing_trading.b4_session544.eligible516",return_value=None):
            self.assertEqual(_session544(inputs,p,entry).reason,"LATER_RAW_BAR_NOT_CAUSAL")
        for field in ("private_stop","private_target","private_atr"):
            changed=replace(entry,private_prior=replace(entry.private_prior,**{field:None}))
            self.assertEqual(_grid544(p,changed,target).reason,"RF_ENTRY_LEVELS_MISSING")
        for field in ("private_pivot","private_max_entry"):
            self.assertEqual(_grid544(p,replace(entry,**{field:None}),target).reason,
                             "RF_ENTRY_LEVELS_MISSING")
        self.assertIs(_intact544(replace(entry.private_prior,private_stop=None),[target]),
                      RangeState385.BLOCKED)

    def test_daily_history_and_raw_path_guard_states(self):
        from unittest.mock import patch
        from swing_trading.b4_session544 import _daily544, _path544
        from swing_trading.s1_context_preview439 import S1State439
        inputs,p=fixture544()
        result=risk542(inputs,p)[0]
        risk=result.private_prior.private_prior
        target=result.private_candidate
        g=p.prior.prior.prior
        rows=inputs.snapshots_for(g.timeframe)
        rf=rows[g.target_index].selected
        prefix="swing_trading.b4_session544."
        for source_state, expected in ((S1State439.MISSING,RangeState385.MISSING),
                                       (S1State439.BLOCKED,RangeState385.BLOCKED)):
            with patch(prefix+"history516",return_value=(None,source_state)):
                self.assertIs(_daily544(inputs,p,risk,target),expected)
        with patch(prefix+"sequence516",return_value=None):
            self.assertIs(_daily544(inputs,p,risk,target),RangeState385.BLOCKED)
            self.assertIsNone(_path544(rows,p,target,rf))
