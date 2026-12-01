"""§554 fictional independent H1/D1 raw matched RVOL candidate."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b1_rf_volume505 import B1RFVolumePlan505
from swing_trading.b5_volume554 import B5VolumePlan554, _validate554
from swing_trading.causal_indicators import VolumeBasis, VolumeBasisWitness, VolumeSessionClass
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b5_confirm553 import fixture553
from test_b5_support552 import rf552
from test_b4_confirm541 import bar541
from test_causal_indicators import snap
from test_s2_rally449 import alter


def fixture554(*,volume=250,threshold=D("2.5"),failed=False,prefix=True):
    inputs,g=fixture553(failed=failed)
    tf=Timeframe.H1
    rows=inputs.snapshots_for(tf)
    if prefix:
        first=rows[0].market_bar_key.bar_start_utc
        older=tuple(bar541(55400+i,tf,first-timedelta(hours=2*(20-i)),D(10),D(12),D(8)) for i in range(20))
        support=g.prior
        early=support.prior
        retest=early.prior
        breakout=retest.prior
        origin=breakout.origin
        origin=replace(origin,history_start=origin.history_start+20,target_index=origin.target_index+20)
        retest=replace(retest,prior=replace(breakout,origin=origin))
        support=replace(support,prior=replace(early,prior=retest),
                        history_start=support.history_start+20,target_index=support.target_index+20)
        g=replace(g,prior=support,support_stop=g.support_stop+20)
        rows=older+rows
    confirm=inputs.snapshots_for(g.timeframe)[g.target_index].selected
    target=bar541(55450,tf,confirm.verified_at_utc+timedelta(minutes=1),D(22),D(23),D(15)).selected
    target=replace(target,volume=volume)
    i=len(rows)
    rows=rows+(snap(target),)
    window=rows[max(0,i-20):i+1]
    w=tuple(VolumeBasisWitness(s.selected,VolumeBasis.RAW_MATCHED_SHARES,"fictional-b5-regime",
                               "fictional-b5-witness-"+str(j),s.selected.verified_at_utc)
            for j,s in enumerate(window))
    if len(w)<21:
        w=(w[0],)*(21-len(w))+w
    p=B1RFVolumePlan505("fictional-b5-policy",(VolumeSessionClass.CONTINUOUS,)*21,w,threshold)
    return alter(inputs,tf,rows),B5VolumePlan554(g,tf,i,target.source_event_ids[0],
        target.observation_revision.source_revision_or_payload_digest,target.verified_at_utc,p)


class B5Volume554Tests(unittest.TestCase):
    def test_variants_strategies_and_exact_boundary(self):
        for failed,variant in ((False,"B5/E_RECLAIM"),(True,"B5/E_FAILED_BREAK")):
            for strategy in Strategy:
                inputs,p=fixture554(failed=failed)
                r,s=rf552(inputs,p,variant,strategy)
                self.assertIs(r.state,RangeState385.MATCH,r.reason)
                self.assertEqual(r.private_rvol.value,D("2.5"))
                self.assertFalse(s["phases"][-1]["action_eligible"])

    def test_low_volume_no_default_and_missing(self):
        for kw,state in ((dict(volume=249),RangeState385.NONMATCH),
                         (dict(threshold=None),RangeState385.DISTANCE),
                         (dict(prefix=False),RangeState385.MISSING)):
            inputs,p=fixture554(**kw)
            self.assertIs(rf552(inputs,p)[0].state,state)

    def test_scope_and_witness(self):
        inputs,p=fixture554()
        w=p.volume.witnesses[-1]
        for bad in (replace(w,basis=VolumeBasis.UNKNOWN),replace(w,candle=p.volume.witnesses[0].candle),
                    replace(w,verified_at_utc=w.verified_at_utc+timedelta(seconds=1))):
            q=replace(p,volume=replace(p.volume,witnesses=p.volume.witnesses[:-1]+(bad,)))
            self.assertIs(rf552(inputs,q)[0].state,RangeState385.BLOCKED)
        for q in (replace(p,event_id="wrong"),replace(p,event_revision="wrong"),
                  replace(p,event_known_at_utc=p.event_known_at_utc+timedelta(seconds=1))):
            self.assertIs(rf552(inputs,q)[0].state,RangeState385.BLOCKED)

    def test_invalid_config_and_prior(self):
        inputs,p=fixture554()
        for q in (replace(p,prior=None),replace(p,timeframe=Timeframe.M15),
                  replace(p,target_index=True),replace(p,volume=replace(p.volume,candidate_min_rvol=D(0)))):
            with self.assertRaises(ValueError):
                _validate554(q)
        self.assertIs(rf552(inputs,replace(p,prior=replace(p.prior,event_id="wrong")))[0].state,RangeState385.BLOCKED)
