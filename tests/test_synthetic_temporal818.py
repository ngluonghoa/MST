from dataclasses import replace
import unittest
from swing_trading.synthetic_temporal809 import holdout_review818
from test_synthetic_temporal809 import day
from test_synthetic_temporal811 import sample811
from test_synthetic_temporal817 import selection817


class Holdout818Tests(unittest.TestCase):
    def test_frozen_selection_and_disjoint_closed_window_review(self):
        s = selection817()
        samples = (sample811("late",14,15),sample811("good",10,11))
        r = holdout_review818(s,samples,day(15))
        self.assertEqual(r.eligible_ids,("good",))
        self.assertEqual(r.purged_ids,("late",))
        self.assertEqual(r,holdout_review818(s,tuple(reversed(samples)),day(15)))
        self.assertNotEqual(r.evidence_digest,holdout_review818(s,samples,day(16)).evidence_digest)
        self.assertNotEqual(r.selection_digest,holdout_review818(
            replace(s,selected_id="candidate-b"),samples,day(15)).selection_digest)
        self.assertFalse(r.holdout_unsealed)
        self.assertFalse(r.historical_backtest_run)
        self.assertEqual(r.decision,"NO_TRADE")
        for bad in ((sample811("val",10,11),),(sample811("outside",9,10),)):
            with self.assertRaises(ValueError):
                holdout_review818(s,bad,day(15))
        with self.assertRaises(ValueError):
            holdout_review818(s,samples,day(14))
