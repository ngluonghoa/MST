import unittest
from swing_trading.synthetic_cycles749 import CycleChain752,ChainCurve757,chain_report758
from test_synthetic_cycles750 import second750
from test_synthetic_cycles757 import curve757


class ChainReport758Tests(unittest.TestCase):
    def test_reproducible_no_authority_chain_report(self):
        chain = CycleChain752(second750())
        curve = ChainCurve757(chain,tuple(curve757(c) for c in chain.cycles))
        a = chain_report758(curve)
        self.assertEqual(a,chain_report758(curve))
        self.assertEqual(a.cycles,2)
        self.assertEqual(a.cash.final_cash,chain.final_cash)
        self.assertEqual(a.max_drawdown,curve.max_drawdown)
        self.assertEqual(a.decision,"NO_TRADE")
        self.assertFalse(a.validated_backtest)
        with self.assertRaises(ValueError):
            chain_report758(None)
