from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_experiment709 import BootstrapPolicy716, nominal_mean_interval716


class Bootstrap716Tests(unittest.TestCase):
    def test_explicit_assumption_seed_and_bounds(self):
        p = BootstrapPolicy716(42,200,True)
        values = (Fraction(-1),Fraction(0),Fraction(2))
        a = nominal_mean_interval716(values,p)
        self.assertEqual(a,nominal_mean_interval716(values,p))
        self.assertLessEqual(a[0],Fraction(1,3))
        self.assertGreaterEqual(a[1],Fraction(1,3))
        self.assertEqual(nominal_mean_interval716((Fraction(2),)*3,p),(2,2))
        self.assertIsNone(nominal_mean_interval716(values,replace(p,assume_iid=False)))
        self.assertIsNone(nominal_mean_interval716((Fraction(1),),p))
        for changes in ({"seed":-1},{"seed":True},{"replicates":199},{"replicates":2001},{"assume_iid":1}):
            with self.assertRaises(ValueError):
                replace(p,**changes)
        with self.assertRaises(ValueError):
            nominal_mean_interval716(values,None)
        with self.assertRaises(ValueError):
            nominal_mean_interval716((Fraction(1),)*4096,replace(p,replicates=2000))
