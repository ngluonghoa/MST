from dataclasses import replace
import unittest
from swing_trading.synthetic_shared879 import initial_remaining883, allocate884
from test_synthetic_shared882 import terminals882


class Allocation884Tests(unittest.TestCase):
    def test_shared_capacity_not_duplicated(self):
        e = terminals882()
        q = e.queue.pool.evidence.observations[0]
        a = allocate884(e,q,initial_remaining883(e.queue))
        self.assertEqual(tuple((f.order_id,f.shares) for f in a.fills),(("order-0",200),("order-1",100)))
        self.assertEqual((a.capacity,a.unallocated,a.remaining),(300,0,(("order-0",0),("order-1",100))))
        with self.assertRaises(ValueError):
            allocate884(e,replace(q,available_shares=500),initial_remaining883(e.queue))
