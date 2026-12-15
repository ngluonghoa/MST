import unittest
from scripts.mst_product_pipeline1664 import baseline_inputs,BacktestSourceDenied
from swing_trading.market_data import Timeframe
from test_mst_product_backtest_1662 import source
from test_source_quality import m
class SourceEngineBridgeTests(unittest.TestCase):
    def test_causal_bucket_and_independent_missing_frames(self):
        s=source();v=baseline_inputs(s,cutoff=m(30),m5_armed=False)
        self.assertEqual(v.snapshots_for(Timeframe.M15)[0].selected,s.rows[0])
        self.assertEqual(v.snapshots_for(Timeframe.W1),())
        self.assertFalse(v.safe_readiness()["source_released"])
    def test_known_but_unverified_holds(self):
        with self.assertRaises(BacktestSourceDenied):
            baseline_inputs(source(),cutoff=m(20),m5_armed=False)
