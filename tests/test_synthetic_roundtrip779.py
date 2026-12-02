from dataclasses import replace
import unittest
from swing_trading.synthetic_roundtrip779 import roundtrip_states779
from swing_trading.synthetic_concurrent_sell769 import ConcurrentRoundTrip777,concurrent_sell774
from test_synthetic_concurrent_sell771 import receipts771


def trip779():
    b,e = receipts771()
    return ConcurrentRoundTrip777(b,concurrent_sell774(e))


class States779Tests(unittest.TestCase):
    def test_exact_state_chain_including_clock_boundaries(self):
        t = trip779()
        states = roundtrip_states779(t)
        self.assertEqual(states,(*t.buy.states,t.buy.final,*t.sell.states,t.sell.final))
        self.assertEqual(states[0].cash,t.buy.plan.config.initial_cash)
        self.assertEqual(states[-1],t.sell.final)
        self.assertTrue(all(a.as_of<=b.as_of for a,b in zip(states,states[1:])))
        with self.assertRaises(ValueError):
            roundtrip_states779(None)
        with self.assertRaises(ValueError):
            roundtrip_states779(replace(t,sell=None))
