from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_forward859 import Delivery864, dedup864
from test_synthetic_forward863 import pair863


def delivery864(pair=None):
    p = pair863() if pair is None else pair
    return Delivery864(p.schedule.digest, p.candidate, p.candidate.completed_at)


class Delivery864Tests(unittest.TestCase):
    def test_idempotent_retry_and_conflict(self):
        d = delivery864()
        retry = replace(d, delivered_at=d.delivered_at+timedelta(seconds=1))
        self.assertEqual(dedup864((d, retry)).retry_count, 1)
        self.assertEqual(dedup864((d, retry)).keys, (d.key,))
        conflicting = replace(retry, observation=replace(d.observation, completed_at=retry.delivered_at))
        with self.assertRaises(ValueError):
            dedup864((d, conflicting))
        with self.assertRaises(ValueError):
            replace(d, delivered_at=d.delivered_at-timedelta(seconds=1))
