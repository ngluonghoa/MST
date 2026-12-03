from dataclasses import replace
import unittest
from swing_trading.synthetic_forward859 import Observation862, Role862, Decision862, State861
from test_synthetic_forward859 import plan859
from test_synthetic_forward861 import quality861
from test_synthetic_temporal809 import day


def observation862(index=0, role=Role862.CANDIDATE, state=State861.READY, decision=Decision862.ALERT):
    p = plan859()
    q = quality861(index, state)
    digest = p.holdout.frozen.selected_digest if role is Role862.CANDIDATE else p.baseline_digest
    return Observation862(q, role, digest, decision, q.known_at)


class Observation862Tests(unittest.TestCase):
    def test_no_alert_not_equal_unavailable(self):
        a = observation862()
        for changes in ({"completed_at": day(15)}, {"decision": Decision862.NOT_EVALUATED},
                        {"quality": quality861(state=State861.ERROR)}, {"model_digest": "bad"}):
            with self.assertRaises(ValueError):
                replace(a, **changes)
        q = observation862(state=State861.ERROR, decision=Decision862.NOT_EVALUATED)
        self.assertNotEqual(q.digest, a.digest)
