import unittest
from swing_trading.synthetic_cycles749 import identity751,disjoint751
from test_synthetic_cycles750 import second750


class Identity751Tests(unittest.TestCase):
    def test_global_identity_disjointness(self):
        a,b = second750()
        x,y = identity751(a),identity751(b)
        self.assertEqual((len(x.orders),len(x.alerts),len(x.fills)),(2,2,2))
        disjoint751((x,y))
        for bad in ((x,x),(x,None),[x]):
            with self.assertRaises(ValueError):
                disjoint751(bad)
        with self.assertRaises(ValueError):
            identity751(None)
