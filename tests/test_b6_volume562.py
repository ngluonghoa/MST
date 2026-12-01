"""§562 fictional B6 explicit RVOL candidate across both variants and frames."""
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal as D
import unittest

from swing_trading.b6_volume562 import B6VolumePlan562, _validate562
from swing_trading.causal_indicators import VolumeBasis
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b6_baseline_preview387 import evaluate
from test_b6_bound_rf388 import cfg
from test_b6_rf_volume389 import volume_model, witnesses
from test_b6_h1_volume394 import fixture as h1_fixture, volume_plan as h1_volume
from test_b6_h1_rf393 import h1_config
from test_b6_compression_d1_rvol406 import fixture as compression_d1, cfg as compression_cfg
from test_b6_compression_h1_rvol407 import fixture as compression_h1, volume_plan as compression_volume
from test_b6_compression_h1_rf405 import config as compression_h1_cfg


def fixture562(*,compression=False,h1=False,price=D(113),threshold=D("2.5")):
    if compression and h1:
        data= compression_h1(price=price)
        p= compression_h1_cfg(index=20)
        p=replace(p,rf=replace(p.rf,volume=compression_volume(data)))
    elif compression:
        data=compression_d1(price=price)
        p=compression_cfg(data)
    elif h1:
        data=h1_fixture(price=price)
        p=h1_config(index=20)
        p=replace(p,rf=replace(p.rf,volume=h1_volume(data)))
    else:
        data=volume_model(price=price)
        p=cfg()
        p=replace(p,rf=replace(p.rf,volume=witnesses(data)))
    frame=Timeframe.H1 if h1 else Timeframe.D1
    target=data.snapshots_for(frame)[p.rf.breakout_index].selected
    variant="B6/C_COMPRESSION" if compression else "B6/C_TWO_CONTRACTIONS"
    return data,B6VolumePlan562(p,"fictional-rvol-policy",target.market_bar_key.bar_start_utc,
        threshold,target.source_event_ids[0],target.observation_revision.source_revision_or_payload_digest,
        target.verified_at_utc),variant


def rf562(data,p,variant,strategy=Strategy.SHORT):
    row,safe=evaluate(data,strategy=strategy,cfg=p,variant=variant)
    return row.private_preview.assessments[-1][1],safe


class B6Volume562Tests(unittest.TestCase):
    def test_all_variants_frames_and_strategies(self):
        for compression in (False,True):
            for h1 in (False,True):
                data,p,variant=fixture562(compression=compression,h1=h1)
                for strategy in Strategy:
                    result,safe=rf562(data,p,variant,strategy)
                    self.assertIs(result.state,RangeState385.MATCH,result.reason)
                    self.assertEqual(result.private_rvol.value,D("2.5"))
                    self.assertFalse(safe["phases"][-1]["action_eligible"])
                    self.assertEqual(safe["status"],"UNVERIFIED")

    def test_no_default_and_below_threshold(self):
        for k,state in ((None,RangeState385.DISTANCE),(D("2.51"),RangeState385.NONMATCH)):
            data,p,variant=fixture562(threshold=k)
            self.assertIs(rf562(data,p,variant)[0].state,state)

    def test_cross_event_policy_and_missing_witness(self):
        data,p,variant=fixture562(price=D(110))
        self.assertIs(rf562(data,p,variant)[0].state,RangeState385.BLOCKED)
        data,p,variant=fixture562()
        for q in (replace(p,event_id="wrong"),replace(p,event_revision="wrong"),
                  replace(p,event_known_at_utc=p.event_known_at_utc+timedelta(seconds=1)),
                  replace(p,known_at_utc=p.known_at_utc+timedelta(seconds=1)),
                  replace(p,prior=replace(p.prior,rf=replace(p.prior.rf,volume=None)))):
            self.assertIs(rf562(data,q,variant)[0].state,RangeState385.BLOCKED)

    def test_wrong_raw_witness_and_invalid_config(self):
        data,p,variant=fixture562()
        vol=p.prior.rf.volume
        bad=replace(vol.witnesses[-1],basis=VolumeBasis.ADJUSTED_SHARES)
        prior=replace(p.prior,rf=replace(p.prior.rf,volume=replace(vol,witnesses=vol.witnesses[:-1]+(bad,))))
        self.assertIs(rf562(data,replace(p,prior=prior),variant)[0].state,RangeState385.BLOCKED)
        for q in (replace(p,candidate_min_rvol=D(0)),replace(p,policy_version=""),replace(p,prior=None)):
            with self.assertRaises(ValueError):
                _validate562(q)
