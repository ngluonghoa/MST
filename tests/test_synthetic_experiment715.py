from fractions import Fraction
import unittest
from swing_trading.synthetic_experiment709 import outcome_moments715, closed_moments715
from swing_trading.synthetic_portfolio_metrics699 import outcome_quality703
from test_synthetic_portfolio_metrics699 import scope699


class Moments715Tests(unittest.TestCase):
    def test_exact_variance_and_sample_limits(self):
        m = outcome_moments715((Fraction(1),Fraction(2),Fraction(3)))
        self.assertEqual((m.count,m.mean,m.sample_variance,m.minimum,m.maximum),(3,2,1,1,3))
        self.assertIsNone(outcome_moments715(()).mean)
        self.assertIsNone(outcome_moments715((Fraction(1),)).sample_variance)
        self.assertEqual(closed_moments715(scope699()).mean,outcome_quality703(scope699()).expectancy_net_r)
        self.assertIsNone(closed_moments715(scope699(False)).mean)
        for values in ([Fraction(1)],(1,),(Fraction(1),)*4097):
            with self.assertRaises(ValueError):
                outcome_moments715(values)
