import unittest
from dataclasses import replace
from test_synthetic_multi_regime1021 import study1021
from swing_trading.synthetic_multi_regime1019 import outcomes1026,Regime1019
from swing_trading.synthetic_multi_metrics1009 import realized1010,distribution1012,quality1013


class RegimeOutcomes1026Tests(unittest.TestCase):
    def test_no_empty_denominator_and_total_pnl_conservation(self):
        s = study1021()
        rows = outcomes1026(replace(s,observations=()))
        unknown = next(x for x in rows if x.regime is Regime1019.UNKNOWN)
        self.assertEqual(unknown.realized_pnl,realized1010(s.plan).net_pnl)
        self.assertEqual(unknown.distribution,distribution1012(s.plan))
        self.assertEqual(unknown.quality,quality1013(s.plan))
        for row in rows:
            if row.regime is not Regime1019.UNKNOWN:
                self.assertIsNone(row.quality.expectancy_net_r)
                self.assertIsNone(row.distribution.win_rate)
