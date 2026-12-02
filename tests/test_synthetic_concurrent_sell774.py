from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent_sell769 import concurrent_sell774
from test_synthetic_concurrent_sell771 import receipts771


class Result774Tests(unittest.TestCase):
    def test_exact_replay_trace_and_settlement_cutoff(self):
        _,e = receipts771()
        r = concurrent_sell774(e)
        self.assertEqual(r,concurrent_sell774(e))
        self.assertEqual(r.final.as_of,e.observed_through)
        for changes in ({"states":r.states[:-1]},{"states":list(r.states)},
                        {"final":None},{"final":r.states[0]},{"evidence":None}):
            with self.assertRaises(ValueError):
                replace(r,**changes)
        empty = concurrent_sell774(replace(e,plan=replace(e.plan,results=()),receipts=()))
        self.assertEqual(empty.final,replace(e.plan.initial,as_of=e.observed_through))
