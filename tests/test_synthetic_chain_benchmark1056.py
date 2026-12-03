import unittest
from fractions import Fraction as F
from test_synthetic_chain_benchmark1054 import rows1054
from swing_trading.synthetic_chain_benchmark1049 import support1056, Return1053


class PairedSupport1056Tests(unittest.TestCase):
    def test_matched_cycles_not_lot_count_or_trade_probability(self):
        rows = rows1054()+(Return1053(2,F(108),F(108),F(121),F(121)),)
        s = support1056(rows)
        self.assertEqual((s.wins,s.losses,s.ties,s.count),(1,1,1,3))
        self.assertEqual(s.outperformance_fraction,F(1,3))
