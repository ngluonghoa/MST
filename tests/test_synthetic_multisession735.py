from dataclasses import replace
import unittest
from swing_trading.synthetic_multisession729 import multi_session735
from swing_trading.synthetic_execution659 import Lifecycle666
from test_synthetic_multisession730 import schedule730


class Result735Tests(unittest.TestCase):
    def test_exact_result_no_forged_steps_or_lifecycle(self):
        s = schedule730()
        r = multi_session735(s)
        self.assertEqual(r.state.state,Lifecycle666.FILLED)
        self.assertEqual(r,multi_session735(s))
        for changes in ({"steps":r.steps[::-1]},{"steps":r.steps[:-1]},{"steps":list(r.steps)},
                        {"state":replace(r.state,filled=100)},{"state":None},{"schedule":None}):
            with self.assertRaises(ValueError):
                replace(r,**changes)
