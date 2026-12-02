import unittest
from swing_trading.synthetic_temporal809 import partition813
from test_synthetic_temporal809 import day
from test_synthetic_temporal810 import plan810
from test_synthetic_temporal811 import sample811


class Partition813Tests(unittest.TestCase):
    def test_inventory_is_complete_unique_and_order_independent(self):
        p = plan810()
        rows = (sample811("c",10,11),sample811("b",3,4),sample811("a",0,1))
        actual = partition813(p,rows,day(9))
        self.assertEqual(tuple(x.sample_id for x in actual),("a","b","c"))
        self.assertEqual(actual,partition813(p,tuple(reversed(rows)),day(9)))
        self.assertEqual(partition813(p,(),day(9)),())
        for bad in ((rows[0],rows[0]),[rows[0]],(None,)):
            with self.assertRaises(ValueError):
                partition813(p,bad,day(9))
