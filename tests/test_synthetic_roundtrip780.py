import unittest
from swing_trading.synthetic_roundtrip779 import roundtrip_states779,transition_keys780
from test_synthetic_roundtrip779 import trip779


class Labels780Tests(unittest.TestCase):
    def test_complete_ordered_phase_and_transition_keys(self):
        t = trip779()
        rows = transition_keys780(t)
        self.assertEqual(tuple(r.ordinal for r in rows),tuple(range(len(rows))))
        self.assertEqual(tuple(r.at for r in rows),tuple(s.as_of for s in roundtrip_states779(t)))
        self.assertEqual(rows[0].kind,"INITIAL")
        self.assertEqual(rows[-1].kind,"FINAL_CUTOFF")
        i = len(t.buy.states)
        self.assertEqual((rows[i].kind,rows[i+1].kind),("BUY_CUTOFF","FREEZE"))
        self.assertTrue(all(r.identity for r in rows if r.kind in {"Reserve719","Buy720","SaleRecord682","CashReceipt684"}))
