import unittest
from dataclasses import replace
from scripts.mst_product_backtest1662 import prepare_backtest_replay, BacktestSourceDenied
from swing_trading.backtest import ExperimentManifest
from test_mst_product_backtest_1662 import source
from test_source_quality import m
class Rules:
    def evaluate(self,*_): raise AssertionError("input replay must not score or trade")
class ReplayInputTests(unittest.TestCase):
    def test_historical_input_hold_then_ready(self):
        s=source();manifest=ExperimentManifest("experiment",m(40),s.source_snapshot_ids[0],"rule-v1")
        r=prepare_backtest_replay(s,manifest=manifest,cutoffs=(m(20),m(30)),rules=Rules())
        self.assertEqual([x.status for x in r],["HOLD_SOURCE_INPUT","REPLAY_INPUT_READY_REVIEW_ONLY"])
        self.assertEqual(r[0].event_ids,())
        self.assertEqual(len(r[1].event_ids),1)
    def test_no_future_or_unpinned_manifest(self):
        s=source();manifest=ExperimentManifest("experiment",m(40),s.source_snapshot_ids[0],"rule-v1")
        for c,man in [((m(30),m(20)),manifest),((m(50),),manifest),((m(30),),replace(manifest,source_snapshot_id="other"))]:
            with self.assertRaises(BacktestSourceDenied):
                prepare_backtest_replay(s,manifest=man,cutoffs=c,rules=Rules())
