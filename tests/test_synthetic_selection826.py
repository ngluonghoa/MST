from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_selection819 import VerifiedSelection824,freeze826
from test_synthetic_selection822 import matrix822


class Freeze826Tests(unittest.TestCase):
    def test_digest_binds_scores_and_is_order_independent(self):
        m = matrix822()
        f = freeze826(VerifiedSelection824(m))
        self.assertEqual((f.validation_count,f.candidate_count),(1,2))
        self.assertEqual(f,freeze826(VerifiedSelection824(replace(m,scores=tuple(reversed(m.scores))))))
        a,b = m.scores
        changed = replace(m,scores=(replace(a,net_r=Fraction(3)),b))
        self.assertNotEqual(f.digest,freeze826(VerifiedSelection824(changed)).digest)
        with self.assertRaises(ValueError):
            freeze826(None)
