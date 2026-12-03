import unittest
from test_synthetic_multi_regime1021 import study1021
from swing_trading.synthetic_multi_regime1019 import metrics1027
from swing_trading.synthetic_portfolio_metrics699 import nominal_wilson708


class RegimeMetrics1027Tests(unittest.TestCase):
    def test_duration_and_nominal_interval_explicit_assumption(self):
        s = study1021()
        absent = metrics1027(s,assume_iid=False)
        nominal = metrics1027(s,assume_iid=True)
        for a,b in zip(absent,nominal):
            self.assertIsNone(a.nominal_win_interval)
            d = b.outcomes.distribution
            self.assertEqual(b.nominal_win_interval,nominal_wilson708(d.wins,d.count,assume_iid=True))
            self.assertEqual(a.holding.realized_shares,a.coverage.realized_shares)
            self.assertTrue(b.iid_assumed_not_verified)
        with self.assertRaises(ValueError):
            metrics1027(s,assume_iid="yes")
