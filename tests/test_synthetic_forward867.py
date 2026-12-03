from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_forward859 import Outcome867, performance867
from test_synthetic_forward865 import inventory865
from test_synthetic_temporal809 import day


def outcomes867():
    p = inventory865().pairs[0]
    return (Outcome867(p.candidate.digest, Fraction(2), day(18)),
            Outcome867(p.shadow.digest, Fraction(-1), day(18)))


class Paired867Tests(unittest.TestCase):
    def test_matched_only_and_causal(self):
        i = inventory865()
        a, b = outcomes867()
        self.assertEqual(performance867(i, (a,b)).mean_delta, 3)
        z = performance867(i, (a,))
        self.assertEqual((z.matched_settled,z.missing_pairs), (0,1))
        self.assertIsNone(z.mean_delta)
        for outcomes in ((a,a), (replace(a, known_at=day(15)),), (replace(a, known_at=day(21)),),
                         (replace(a, observation_digest="0"*64),)):
            with self.assertRaises(ValueError):
                performance867(i, outcomes)
