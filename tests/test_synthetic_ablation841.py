import unittest
from swing_trading.synthetic_ablation839 import Mode840,Scan841,scans841
from test_synthetic_ablation839 import opportunity839
from test_synthetic_temporal809 import day


class Scan841Tests(unittest.TestCase):
    def test_exact_adaptive_scope(self):
        c = opportunity839()
        a = Scan841(15,day(1))
        b = Scan841(5,day(2),day(1))
        scans841(Mode840.C_M15_ARMED_M5,(a,b),c)
        for mode,scans in ((Mode840.A_M30,(a,)),(Mode840.B_M15,(b,)),
                           (Mode840.C_M15_ARMED_M5,(b,a)),(Mode840.C_M15_ARMED_M5,(Scan841(5,day(2),day(0)),)),
                           (Mode840.B_M15,(Scan841(15,day(4)),))):
            with self.assertRaises(ValueError):
                scans841(mode,scans,c)
        for args in ((5,day(2),None),(5,day(2),day(2)),(15,day(2),day(1)),(1,day(2),None)):
            with self.assertRaises(ValueError):
                Scan841(*args)
