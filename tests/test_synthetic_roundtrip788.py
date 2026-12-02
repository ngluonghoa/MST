from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_roundtrip779 import marked_round_trip788
from test_synthetic_roundtrip781 import marks781


class Report788Tests(unittest.TestCase):
    def test_report_binds_mark_history_and_no_authority(self):
        e = marks781()
        r = marked_round_trip788(e)
        self.assertEqual(r,marked_round_trip788(e))
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.validated_backtest)
        self.assertEqual(r.execution.remaining_shares,0)
        i = next(i for i,o in enumerate(e.observations) if o.marks)
        o = e.observations[i]
        new = replace(o,marks=tuple(replace(m,price=m.price+Fraction(1)) for m in o.marks))
        changed = marked_round_trip788(replace(e,observations=e.observations[:i]+(new,)+e.observations[i+1:]))
        self.assertNotEqual(r.digest,changed.digest)
        self.assertEqual(r.execution,changed.execution)
