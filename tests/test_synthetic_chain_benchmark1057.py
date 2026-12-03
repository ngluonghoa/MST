import unittest
from test_synthetic_chain_benchmark1054 import rows1054
from swing_trading.synthetic_chain_benchmark1049 import uncertainty1057
from swing_trading.synthetic_experiment709 import BootstrapPolicy716


class PairedUncertainty1057Tests(unittest.TestCase):
    def test_no_unconditional_interval_and_exact_seeded_pairing(self):
        rows = rows1054()
        self.assertIsNone(uncertainty1057(rows,BootstrapPolicy716(9,200,False)).interval)
        policy = BootstrapPolicy716(9,200,True)
        a = uncertainty1057(rows,policy)
        self.assertEqual(a,uncertainty1057(rows,policy))
        self.assertIsNotNone(a.interval)
        self.assertFalse(a.independence_verified)
        self.assertIsNone(uncertainty1057(rows[:1],policy).interval)
