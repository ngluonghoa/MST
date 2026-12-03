import unittest
from dataclasses import replace
from test_synthetic_multi_cash979 import multi_cash979
from test_synthetic_multi_roundtrip1004 import samples1004
from test_synthetic_multi_mark994 import samples994
from swing_trading.synthetic_multi_roundtrip999 import roundtrip1006


class MultiRoundtrip1006Tests(unittest.TestCase):
    def test_initial_capital_same_clock_and_cross_phase_revision(self):
        p = multi_cash979()
        b,s = samples1004(p.buys),samples994(p)
        rows = roundtrip1006(p,b,s,0)
        self.assertEqual(rows[0].equity,p.buys.plan.config.initial_cash)
        self.assertEqual(rows[0].at,rows[1].at)
        self.assertGreater(rows[1].marked_value,0)
        self.assertEqual(tuple(r.at for r in rows[1:]),tuple(x.at for x in b[:-1]+s))
        mark = replace(b[-1].marks[0],revision=b[0].marks[0].revision)
        changed = replace(b[-1],marks=(mark,)+b[-1].marks[1:])
        with self.assertRaises(ValueError):
            roundtrip1006(p,b[:-1]+(changed,),(changed,)+s[1:],0)
