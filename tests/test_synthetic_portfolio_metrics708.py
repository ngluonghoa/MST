import unittest
from swing_trading.synthetic_portfolio_metrics699 import nominal_wilson708, metrics_report708
from test_synthetic_portfolio_metrics706 import inventory706


class Metrics708Tests(unittest.TestCase):
    def test_nominal_interval_requires_explicit_unverified_assumption(self):
        self.assertIsNone(nominal_wilson708(5,10,assume_iid=False))
        self.assertIsNone(nominal_wilson708(0,0,assume_iid=True))
        lo,hi = nominal_wilson708(5,10,assume_iid=True)
        self.assertAlmostEqual(lo,0.236593,places=5)
        self.assertAlmostEqual(hi,0.763407,places=5)
        self.assertEqual(nominal_wilson708(0,1,assume_iid=True)[0],0)
        self.assertEqual(nominal_wilson708(1,1,assume_iid=True)[1],1)
        for args in ((-1,1),(2,1),(True,1),(0,8193)):
            with self.assertRaises(ValueError):
                nominal_wilson708(*args,assume_iid=True)
        with self.assertRaises(ValueError):
            nominal_wilson708(0,1,assume_iid=1)
        a = inventory706()
        r = metrics_report708(a)
        t = metrics_report708(a,assume_iid=True)
        self.assertIsNone(r.nominal_any_fill_interval)
        self.assertFalse(r.iid_assumed_not_verified)
        self.assertTrue(t.iid_assumed_not_verified)
        self.assertEqual(t.nominal_any_fill_interval[1],1)
        self.assertNotEqual(r.digest,t.digest)
        self.assertEqual(r,metrics_report708(a))
        self.assertFalse(t.validated_backtest)
        self.assertEqual(t.decision,"NO_TRADE")
