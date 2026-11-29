"""Fictional inputs for mandatory MST CI quality checks."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from swing_trading.market_data import (
    BarClosure, CanonicalCandle, InstrumentClass, MarketBarKey,
    ObservationRevision, PriceBasis, ProviderObservationKey, Quality, Timeframe,
)

T = datetime(2026, 1, 5, 2, tzinfo=timezone.utc)
S = timedelta(seconds=1)


def candle(value=10):
    price = Decimal(value)
    return CanonicalCandle(
        MarketBarKey("SYNTH", "HOSE", InstrumentClass.STOCK, Timeframe.M5,
                     "SYNTH-SESSION", T, PriceBasis.RAW, "SYNTH-CAL", "SYNTH-AGG"),
        ProviderObservationKey("SYNTH", "fixture", "record"),
        ObservationRevision("R1", "a" * 64, T + 300*S, T + 301*S),
        T + 300*S, price, price + 1, price - 1, price, 100,
        Quality.VERIFIED, BarClosure.CLOSED, 5, 5, Decimal(1000),
    )
