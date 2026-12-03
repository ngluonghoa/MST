from datetime import datetime, timedelta, timezone
import unittest
from swing_trading.synthetic_temporal809 import Fold809,Window809


def day(n):
    return datetime(2026,1,1,tzinfo=timezone.utc)+timedelta(days=n)


class Window809Tests(unittest.TestCase):
    def test_half_open_and_explicit_utc(self):
        w = Window809(Fold809.DEVELOPMENT,day(0),day(3))
        self.assertTrue(w.contains(day(0)))
        self.assertFalse(w.contains(day(3)))
        self.assertFalse(w.contains(day(-1)))
        for a,b in ((day(0),day(0)),(day(1),day(0)),(day(0).replace(tzinfo=None),day(3))):
            with self.assertRaises(ValueError):
                Window809(Fold809.DEVELOPMENT,a,b)
        with self.assertRaises(ValueError):
            Window809("DEVELOPMENT",day(0),day(3))
