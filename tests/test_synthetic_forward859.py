from dataclasses import replace
import unittest
from swing_trading.synthetic_forward859 import ForwardPlan859
from test_synthetic_selection827 import holdout827
from test_synthetic_temporal809 import day


def plan859():
    h = holdout827()
    baseline = next(c for c in h.verified.matrix.family.candidates
                    if c.candidate_id != h.verified.selected.candidate_id)
    return ForwardPlan859(h, baseline.candidate_id, day(0), day(15), day(16), day(20))


class Forward859Tests(unittest.TestCase):
    def test_disjoint_frozen_shadow_plan(self):
        p = plan859()
        self.assertNotEqual(p.baseline_digest, p.holdout.frozen.selected_digest)
        self.assertNotEqual(p.digest, replace(p, stop=day(21)).digest)
        for changes in ({"baseline_declared_at": day(11)}, {"declared_at": day(14)},
                        {"start": day(14)}, {"stop": day(16)}, {"baseline_id": "missing"},
                        {"baseline_id": p.holdout.verified.selected.candidate_id}):
            with self.assertRaises(ValueError):
                replace(p, **changes)
