from fractions import Fraction
import unittest
from swing_trading.synthetic_attribution799 import allocations801,concentration_breaches806,concentration_peaks805
from test_synthetic_roundtrip781 import marks781


class Breaches806Tests(unittest.TestCase):
    def test_explicit_threshold_strictness_and_invalid_limit(self):
        e = marks781()
        p = concentration_peaks805(e)
        peak = max(x.weight for x in p)
        self.assertEqual(concentration_breaches806(e,peak),())
        limit = peak/2
        rows = concentration_breaches806(e,limit)
        self.assertTrue(rows)
        self.assertEqual(tuple((r.ordinal,r.instrument_id,r.venue,r.weight) for r in rows),
                         tuple((a.ordinal,i,v,w) for a in allocations801(e)
                               for i,v,w in a.instruments if w>limit))
        for bad in (0,Fraction(0),Fraction(2),0.5):
            with self.assertRaises(ValueError):
                concentration_breaches806(e,bad)
