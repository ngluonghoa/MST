from dataclasses import replace
import unittest
from swing_trading.synthetic_experiment709 import OrderBook711
from test_synthetic_experiment709 import submissions709
from test_synthetic_experiment710 import histories710


def book711():
    return OrderBook711(submissions709(),histories710())


class Book711Tests(unittest.TestCase):
    def test_exact_complete_history_inventory(self):
        b = book711()
        a,c = b.histories
        self.assertEqual(len(b.histories),2)
        for changes in ({"submissions":None},{"histories":(a,)},{"histories":(None,)},
                        {"histories":(a,a,c)},
                        {"histories":(a,replace(c,fills=(replace(c.fills[0],observation_id=a.fills[0].observation_id),)))}):
            with self.assertRaises(ValueError):
                replace(b,**changes)
