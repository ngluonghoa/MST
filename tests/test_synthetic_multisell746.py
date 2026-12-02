from dataclasses import replace
import unittest
from swing_trading.synthetic_multisell739 import multi_sell746
from test_synthetic_multisell744 import two_sessions744


class Result746Tests(unittest.TestCase):
    def test_reproducible_result_rejects_forged_evidence(self):
        a = two_sessions744()
        r = multi_sell746(a)
        self.assertEqual(r,multi_sell746(a))
        for changes in ({"records":r.records[::-1]},{"records":r.records[:-1]},
                        {"order_state":replace(r.order_state,filled=100)},
                        {"liquidation":a.schedule.initial},{"inventory":None}):
            with self.assertRaises(ValueError):
                replace(r,**changes)
