"""§517 fictional pullback candidate only."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest
from unittest.mock import patch

from swing_trading.b2_pullback517 import B2PullbackPlan517, _shape517, _pullback517
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.s1_context_preview439 import S1State439
from test_b2_context516 import fixture, run
from test_causal_indicators import make_bar, snap
from test_s2_rally449 import alter


def model517(*, close=D(11), low=D(10), k=D(0), rising=True):
    inputs, p = fixture(rising=rising)
    daily = inputs.snapshots_for(Timeframe.D1)
    start = daily[0].market_bar_key.bar_start_utc
    prefix = tuple(snap(make_bar(3200+i, start=start-timedelta(days=6-i))) for i in range(6))
    inputs = alter(inputs, Timeframe.D1, prefix+daily)
    p = replace(p, trend=replace(p.trend, start=6, stop=15))
    anchor = inputs.snapshots_for(Timeframe.M15)[0]
    anchor = snap(replace(anchor.selected,low=D(12)))
    target = snap(make_bar(3300, timeframe=Timeframe.M15, start=anchor.market_bar_key.bar_start_utc+timedelta(minutes=20),
                           open_price=D(12), high=max(D(13), close), low=min(low, close), close=close))
    inputs = alter(inputs, Timeframe.M15, (anchor,target))
    return inputs, B2PullbackPlan517(p, 1, 0, 15, k)


class B2Pullback517Tests(unittest.TestCase):
    def test_exact_boundary_and_strategies(self):
        for strategy in Strategy:
            inputs, p = model517()
            row, _ = run(inputs,p,strategy)
            proof = row.private_preview.assessments[-1][1]
            self.assertIs(proof.state,S1State439.MATCH)
            self.assertEqual(proof.private_distance,D(0))
            self.assertGreater(proof.private_atr,D(0))
            self.assertFalse(row.private_preview.action_eligible)

    def test_far_below_floor_or_no_pullback(self):
        for kw in (dict(low=D(11)),dict(close=D(9),low=D(8)),dict(close=D(13)),dict(k=None)):
            inputs,p = model517(**kw)
            state = run(inputs,p)[0].private_preview.assessments[-1][1].state
            self.assertIs(state,S1State439.DISTANCE if kw.get("k",1) is None else S1State439.NONMATCH)

    def test_r0_nonmatch_blocks_and_target_missing(self):
        inputs,p = model517(rising=False)
        self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)
        inputs,p = model517()
        self.assertIs(run(inputs,replace(p,target_index=2))[0].private_preview.assessments[-1][1].state,S1State439.MISSING)

    def test_missing_causal_path_or_target_or_atr(self):
        inputs,p = model517()
        for name,value in (("eligible516",None),("_path517",None),("inspect_target_d1_atr",None),("inspect_target_d1_atr",D(0))):
            with self.subTest(name=name), patch("swing_trading.b2_pullback517."+name,return_value=value):
                self.assertIs(run(inputs,p)[0].private_preview.assessments[-1][1].state,S1State439.BLOCKED)
        rows = inputs.snapshots_for(Timeframe.M15)
        late = snap(replace(rows[0].selected,verified_at_utc=rows[1].market_bar_key.bar_start_utc+timedelta(minutes=1)))
        context = run(inputs,p.prior)[0].private_preview.assessments[0][1]
        self.assertIs(_pullback517(alter(inputs,Timeframe.M15,(late,rows[1])),p,context).state,S1State439.BLOCKED)

    def test_reject_config(self):
        inputs,p = model517()
        for bad in (replace(p,prior=None),replace(p,target_index=True),replace(p,target_index=0),
                    replace(p,atr_start=-1),replace(p,atr_stop=14),replace(p,candidate_k_near=D(-1)),
                    replace(p,candidate_k_near=True),replace(p,candidate_k_near=D("NaN"))):
            self.assertIsNone(run(inputs,bad)[0].private_preview)

    def test_missing_support_values_block_even_matched_context(self):
        inputs,p = model517()
        context = run(inputs,p.prior)[0].private_preview.assessments[0][1]
        bars = [x.selected for x in inputs.snapshots_for(Timeframe.M15)]
        for bad in (replace(context,private_support=None),replace(context,private_d1_hl=None)):
            self.assertIs(_shape517(p,bad,bars[-1],bars[:-1],D(1)).state,S1State439.BLOCKED)
