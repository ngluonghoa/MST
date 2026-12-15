import unittest
from dataclasses import replace
from scripts.mst_product_backtest1662 import PinnedBacktestSource, BacktestSourceDenied
from test_source_quality import candle, m
def source(rows=None):
    a=candle()
    obs=replace(a.observation_key,project_id="MST")
    rev=replace(a.observation_revision,observation_key=obs)
    a=replace(a,observation_key=obs,observation_revision=rev)
    k=a.market_bar_key
    return PinnedBacktestSource(obs.provider_id,k.instrument_id,k.exchange,k.price_basis,
                                (a.provenance.source_snapshot_id,),(k,),(a,) if rows is None else rows)
class PinnedReplayTests(unittest.TestCase):
    def test_verified_at_is_not_backdated(self):
        s=source()
        self.assertEqual(s.frame(m(20)).events,())
        with self.assertRaises(BacktestSourceDenied): s.available_events(m(20))
        self.assertEqual(s.available_events(m(30))[0].first_known_time_utc,m(25))
    def test_correction_conflict_and_wrong_provider(self):
        s=source();a=s.rows[0]
        revision=replace(a.observation_revision,source_revision_or_payload_digest="r2",first_known_time_utc=m(40),retrieved_at_utc=m(41))
        b=replace(a,observation_revision=revision,retrieved_at_utc=m(41),verified_at_utc=m(42))
        x=source((a,b))
        self.assertEqual(len(x.available_events(m(30))),1)
        self.assertEqual(x.frame(m(50)).blocked[0][1],"SOURCE_OR_REVISION_CONFLICT")
        with self.assertRaises(BacktestSourceDenied): x.available_events(m(50))
        with self.assertRaises(BacktestSourceDenied): replace(s,provider="OTHER")
