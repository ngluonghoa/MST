"""P5 chronological candidate walk-forward orchestration (E01/E03/D04).
Inputs remain source-pinned review evidence. This is not an authenticated
holdout, calibrated model, licensed historical test, fill or trade authority.
No automatic selection or tuning; existing shared detector performs replay.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import re
from scripts.mst_product_backtest1662 import PinnedBacktestSource
from scripts.mst_product_pipeline1664 import replay_pinned_candidates
from swing_trading.unified_mode459 import CandidateProfile459, _typed
from swing_trading.validation_replay461 import ValidationPlan461
from swing_trading.cross_zone_validation630 import CrossZoneSequence630
from swing_trading.detector_phase_validation649 import phase_geometry657


class WalkForwardDenied(ValueError):
    """Fixed, non-sensitive diagnostics."""


def _times(values, limit):
    if (type(values) is not tuple or not 1 <= len(values) <= limit
            or any(type(t) is not datetime or t.tzinfo is not timezone.utc for t in values)
            or any(a >= b for a,b in zip(values,values[1:]))):
        raise WalkForwardDenied("ordered explicit UTC cutoffs required")
    return values


def _seconds(value):
    if type(value) is not int or not 0 <= value <= 31622400:
        raise WalkForwardDenied("bounded explicit time gap required")
    return value


@dataclass(frozen=True)
class FoldWindow:
    number: int
    train: tuple[datetime, ...]
    score: tuple[datetime, ...]
    horizon_seconds: int
    embargo_seconds: int

    def __post_init__(self):
        if type(self.number) is not int or not 1 <= self.number <= 33:
            raise WalkForwardDenied("bounded fold number required")
        _times(self.train, 256)
        _times(self.score, 32)
        gap = _seconds(self.horizon_seconds) + _seconds(self.embargo_seconds)
        if self.train[-1] >= self.score[0] or self.train[-1] + timedelta(seconds=gap) > self.score[0]:
            raise WalkForwardDenied("training label horizon overlaps scoring embargo")
