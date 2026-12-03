from dataclasses import replace
import unittest
from swing_trading.synthetic_selection819 import Matrix822
from test_synthetic_temporal809 import day
from test_synthetic_selection820 import family820
from test_synthetic_selection821 import score821


def matrix822():
    f = family820()
    return Matrix822(f,(score821(f.candidates[0]),score821(f.candidates[1],n=-1)))


class Matrix822Tests(unittest.TestCase):
    def test_matched_complete_causal_validation_inventory(self):
        m = matrix822()
        a,b = m.scores
        for scores in ((a,),(a,a),(a,replace(b,sample_id="train")),
                       (a,replace(b,known_at=day(5))),(a,replace(b,known_at=day(10))),
                       (a,replace(b,candidate_digest="0"*64)),[a,b]):
            with self.assertRaises(ValueError):
                replace(m,scores=scores)
        self.assertEqual(len(m.scores),2)
