import unittest
from fractions import Fraction
from swing_trading.synthetic_cycles749 import CycleChain752,chain_outcomes754
from swing_trading.synthetic_portfolio_metrics699 import closed_lots701
from test_synthetic_cycles750 import second750


class Outcomes754Tests(unittest.TestCase):
    def test_pooled_closed_lot_metrics(self):
        a,b = second750()
        r = chain_outcomes754(CycleChain752((a,b)))
        lots = [l for c in (a,b) for l in closed_lots701(c.book.book.submissions.scope)]
        self.assertEqual(r.count,2)
        self.assertEqual(r.wins+r.losses+r.flats,r.count)
        self.assertEqual(r.expectancy_net_r,sum(l.net_r for l in lots)/2)
        losses = sum(-l.net_pnl for l in lots if l.net_pnl<0)
        gains = sum(l.net_pnl for l in lots if l.net_pnl>0)
        self.assertEqual(r.profit_factor,Fraction(gains,losses) if losses else None)
        with self.assertRaises(ValueError):
            chain_outcomes754(None)
