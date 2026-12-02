from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_selection819 import Candidate819


def candidate819(key="candidate-a",n=1):
    return Candidate819(key,(("threshold",Fraction(n)),))


class Candidate819Tests(unittest.TestCase):
    def test_exact_parameter_identity(self):
        a = candidate819()
        self.assertEqual(a.digest,candidate819().digest)
        self.assertNotEqual(a.digest,candidate819(n=2).digest)
        for changes in ({"candidate_id":""},{"parameters":()},
                        {"parameters":(("x",1),)},
                        {"parameters":(("x",Fraction(1)),("x",Fraction(2)))},
                        {"parameters":(("z",Fraction(1)),("a",Fraction(2)))}):
            with self.assertRaises(ValueError):
                replace(a,**changes)
