from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_attribution799 import instrument_movements803
from swing_trading.synthetic_roundtrip779 import equity_rows783
from test_synthetic_roundtrip781 import marks781


class Movement803Tests(unittest.TestCase):
    def test_exact_quantity_repricing_convention(self):
        e = marks781()
        constant = instrument_movements803(e)
        self.assertTrue(all(x.repricing_change==0 for r in constant for x in r))
        i = next(i for i,(a,b) in enumerate(zip(e.observations,e.observations[1:]),1)
                 if {(m.instrument_id,m.venue) for m in a.marks} &
                    {(m.instrument_id,m.venue) for m in b.marks})
        o = e.observations[i]
        changed = replace(o,marks=tuple(replace(m,price=m.price+Fraction(1)) for m in o.marks))
        e = replace(e,observations=e.observations[:i]+(changed,)+e.observations[i+1:])
        moves = instrument_movements803(e)
        self.assertTrue(any(x.repricing_change!=0 for r in moves for x in r))
        rows = equity_rows783(e)
        for a,b,ms in zip(rows,rows[1:],moves):
            self.assertTrue(all(m.value_change==m.quantity_change_at_mark+m.repricing_change for m in ms))
            self.assertEqual(sum((m.value_change for m in ms),Fraction(0)),
                             b.marked_holdings-a.marked_holdings)
