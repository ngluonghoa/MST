import unittest
from test_synthetic_multi_cycles1032 import chain1032
from test_synthetic_multi_roundtrip1004 import samples1004
from test_synthetic_multi_mark994 import samples994
from swing_trading.synthetic_multi_cycles1029 import CycleMarks1037,marked1037


def marks1037(c):
    return tuple(CycleMarks1037(samples1004(x.plan.buys),samples994(x.plan),0) for x in c.cycles)


class ChainMarked1037Tests(unittest.TestCase):
    def test_global_path_exact_capital_and_clock(self):
        c = chain1032()
        s = marks1037(c)
        r = marked1037(c,s)
        self.assertEqual(r.rows[0].equity,c.initial_cash)
        self.assertEqual(r.rows[-1].equity,c.final_cash)
        self.assertTrue(all(a.at<=b.at for a,b in zip(r.rows,r.rows[1:])))
        self.assertEqual(r.rows,tuple(p for report in r.reports for p in report.rows))
        with self.assertRaises(ValueError):
            marked1037(c,s[:1])
