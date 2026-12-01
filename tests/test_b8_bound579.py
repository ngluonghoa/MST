"""§579 exact B8 causal witnesses, synthetic only."""
from dataclasses import replace
from datetime import timedelta
import unittest

from swing_trading.b8_causal_execution579 import B8BoundPlan579, inspect_b8_bound579_preview
from swing_trading.contracts import Strategy
from swing_trading.market_data import Timeframe
from swing_trading.range_baseline_preview385 import RangeState385
from test_b8_full_base436 import full_base
from test_b8_full_tod437 import full_tod


def fixture579(tf=Timeframe.D1,strategy=Strategy.SHORT,tod=False):
    data,g=(full_tod(tf,strategy) if tod else full_base(tf,strategy))
    g=replace(g,strict_candidate_evidence=False,rf=replace(g.rf,risk=None,extension=None,
        band=None,settlement=None,liquidity=None,portfolio=None))
    m=data.snapshots_for(Timeframe.M15)
    early=m[g.target_index+2].selected
    rf=data.snapshots_for(tf)[g.rf.breakout_index].selected
    p=B8BoundPlan579(g,"fixture-event-policy",m[g.target_index].market_bar_key.bar_start_utc,
        early.source_event_ids[0],early.observation_revision.source_revision_or_payload_digest,early.verified_at_utc,
        rf.source_event_ids[0],rf.observation_revision.source_revision_or_payload_digest,rf.verified_at_utc)
    return data,p,("B8/INTRADAY_RVOL_TOD_PENDING" if tod else "B8/BASE")


def bound579(data,p,v,strategy=Strategy.SHORT):
    return inspect_b8_bound579_preview(data,strategy=strategy,variant_id=v,plan=p).assessments[-1][1]


class B8Bound579Tests(unittest.TestCase):
    def test_positive_both_frames_strategies_variants(self):
        for tf in (Timeframe.D1,Timeframe.H1):
            for strategy in Strategy:
                for tod in (False,True):
                    data,p,v=fixture579(tf,strategy,tod)
                    r=bound579(data,p,v,strategy)
                    self.assertIs(r.state,RangeState385.MATCH,r.reason)
                    self.assertEqual(r.private_rf_bar.source_event_ids[0],p.rf_event_id)

    def test_exact_events_revisions_clocks(self):
        data,p,v=fixture579()
        for kw in (dict(early_event_id="wrong"),dict(rf_revision="wrong"),
                   dict(rf_known_at_utc=p.rf_known_at_utc+timedelta(seconds=1)),
                   dict(known_at_utc=p.known_at_utc+timedelta(seconds=1))):
            self.assertIs(bound579(data,replace(p,**kw),v).state,RangeState385.BLOCKED)

    def test_required_volume_and_scope(self):
        data,p,v=fixture579()
        g=p.prior
        self.assertIs(bound579(data,replace(p,prior=replace(g,rf=replace(g.rf,volume=None,candidate_min_rvol=None))),v).state,RangeState385.MISSING)
        with self.assertRaises(ValueError):
            bound579(data,replace(p,prior=replace(g,strict_candidate_evidence=True)),v)
