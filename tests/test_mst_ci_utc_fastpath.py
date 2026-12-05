"""Exact old UTC validator oracle, including polymorphic failure semantics."""
from datetime import datetime, timedelta, timezone, tzinfo
import unittest
from swing_trading.replay import require_utc


def old_require_utc(value):
    if value.tzinfo is None or value.utcoffset() != timezone.utc.utcoffset(value):
        raise ValueError("Expected timezone-aware UTC")
    return value


class Offset(tzinfo):
    def __init__(self, delta):
        self.delta = delta
    def utcoffset(self, dt):
        return self.delta
    def dst(self, dt):
        return None


class Exploding(datetime):
    def utcoffset(self):
        raise RuntimeError('polymorphic offset')


class NonUTC(datetime):
    def utcoffset(self):
        return timedelta(hours=1)


class FastUTCOracleTests(unittest.TestCase):
    def check(self, value):
        try:
            result=old_require_utc(value)
        except Exception as exc:
            with self.assertRaises(type(exc)) as caught:
                require_utc(value)
            self.assertEqual(str(caught.exception),str(exc))
        else:
            self.assertIs(require_utc(value),result)

    def test_builtin_dates_exact_identity(self):
        for year in (1,1970,2000,2026,9999):
            for fold in (0,1):
                for zone in (None,timezone.utc,timezone(timedelta(hours=1)),
                             timezone(timedelta(0),'alias'),Offset(timedelta(0)),Offset(None)):
                    with self.subTest(year=year,fold=fold,zone=zone):
                        self.check(datetime(year,1,1,tzinfo=zone,fold=fold))

    def test_polymorphic_paths_never_bypass_original_behavior(self):
        for value in (Exploding(2026,1,1,tzinfo=timezone.utc),
                      NonUTC(2026,1,1,tzinfo=timezone.utc),
                      datetime(2026,1,1,tzinfo=Offset(timedelta(hours=-2))), None, 'UTC'):
            self.check(value)

    def test_custom_zero_offset_called_on_every_validation(self):
        class Count(Offset):
            calls=0
            def utcoffset(self,dt):
                self.calls += 1
                return super().utcoffset(dt)
        zone=Count(timedelta(0)); d=datetime(2026,1,1,tzinfo=zone)
        for i in range(4):
            self.assertIs(require_utc(d),d)
            self.assertEqual(zone.calls,i+1)
