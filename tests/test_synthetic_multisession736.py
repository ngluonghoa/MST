import unittest
from swing_trading.synthetic_multisession729 import multi_session735,buy_proofs736
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_execution659 import T
from test_synthetic_multisession730 import schedule730


class Proofs736Tests(unittest.TestCase):
    def test_exact_proofs_and_no_fabricated_unfilled_evidence(self):
        s = schedule730()
        r = multi_session735(s)
        p = buy_proofs736(r)
        self.assertEqual(tuple(x.fill for x in p),tuple(x.fill for x in r.steps))
        self.assertEqual(tuple(x.remaining for x in p),(200,100))
        self.assertTrue(all(x.cutoff==x.fill.event_utc for x in p))
        self.assertEqual(buy_proofs736(multi_session735(s,Terminal666(s.order.order_id,Lifecycle666.REJECTED,T,T,"fixture"))),())
        with self.assertRaises(ValueError):
            buy_proofs736(None)
