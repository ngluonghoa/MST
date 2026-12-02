from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent759 import concurrent_result765
from test_synthetic_concurrent760 import plan760


class Result765Tests(unittest.TestCase):
    def test_exact_state_trace_and_common_cutoff(self):
        p = plan760()
        r = concurrent_result765(p)
        self.assertEqual(r,concurrent_result765(p))
        self.assertEqual(r.final.as_of,p.cutoff)
        for changes in ({"states":r.states[:-1]},{"states":list(r.states)},
                        {"final":r.states[0]},{"final":None},{"plan":None}):
            with self.assertRaises(ValueError):
                replace(r,**changes)
        empty = concurrent_result765(replace(p,buys=()))
        self.assertEqual(empty.final.as_of,p.cutoff)
        self.assertEqual(empty.final.cash,p.config.initial_cash)
