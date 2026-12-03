from dataclasses import replace
import unittest
from swing_trading.synthetic_forward859 import Pair863, Role862, State861, Decision862
from test_synthetic_forward860 import schedule860
from test_synthetic_forward862 import observation862
from test_synthetic_temporal809 import day


def pair863(index=0, state=State861.READY, candidate=Decision862.ALERT, shadow=Decision862.ALERT):
    return Pair863(schedule860(), observation862(index, Role862.CANDIDATE, state, candidate),
                   observation862(index, Role862.SHADOW, state, shadow))


class Pair863Tests(unittest.TestCase):
    def test_exact_matched_shadow(self):
        p = pair863()
        for changes in ({"shadow": observation862(1, Role862.SHADOW)}, {"shadow": p.candidate},
                        {"shadow": replace(p.shadow, model_digest=p.candidate.model_digest)},
                        {"shadow": replace(p.shadow, completed_at=day(20))}):
            with self.assertRaises(ValueError):
                replace(p, **changes)
        self.assertEqual(p.scan_id, "a")
