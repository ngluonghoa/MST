"""§809–818 synthetic temporal isolation contracts; no historical or trade authority."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
from .replay import require_utc


class Fold809(str, Enum):
    DEVELOPMENT = "DEVELOPMENT"
    VALIDATION = "VALIDATION"
    HOLDOUT = "HOLDOUT"


@dataclass(frozen=True)
class Window809:
    fold: Fold809
    start: datetime
    stop: datetime

    def __post_init__(self) -> None:
        require_utc(self.start)
        require_utc(self.stop)
        if type(self.fold) is not Fold809 or self.start >= self.stop:
            raise ValueError("MST_809_EXACT_HALF_OPEN_WINDOW")

    def contains(self, at: datetime) -> bool:
        require_utc(at)
        return self.start <= at < self.stop

@dataclass(frozen=True)
class TemporalPlan810:
    development: Window809
    validation: Window809
    holdout: Window809
    embargo_seconds: int
    frozen_at: datetime

    def __post_init__(self) -> None:
        require_utc(self.frozen_at)
        if type(self.embargo_seconds) is not int or not 0 <= self.embargo_seconds <= 31622400:
            raise ValueError("MST_810_EXPLICIT_EMBARGO_SECONDS")
        for window,fold in zip(self.windows,tuple(Fold809)):
            if type(window) is not Window809 or window.fold is not fold:
                raise ValueError("MST_810_EXACT_FOLD_ORDER")
            window.__post_init__()
        gap = timedelta(seconds=self.embargo_seconds)
        for a,b in zip(self.windows,self.windows[1:]):
            if b.start-a.stop < gap:
                raise ValueError("MST_810_CHRONOLOGY_AND_EMBARGO")
        if self.frozen_at > self.holdout.start:
            raise ValueError("MST_810_FREEZE_BEFORE_HOLDOUT")

    @property
    def windows(self) -> tuple[Window809,Window809,Window809]:
        return self.development,self.validation,self.holdout

@dataclass(frozen=True)
class Footprint811:
    sample_id: str
    decision_at: datetime
    feature_known_at: datetime
    label_end: datetime
    label_known_at: datetime
    holding_end: datetime

    def __post_init__(self) -> None:
        for at in (self.decision_at,self.feature_known_at,self.label_end,self.label_known_at,self.holding_end):
            require_utc(at)
        if type(self.sample_id) is not str or not self.sample_id.strip():
            raise ValueError("MST_811_EXACT_SAMPLE_ID")
        if self.feature_known_at > self.decision_at:
            raise ValueError("MST_811_FEATURE_LOOKAHEAD")
        if not self.decision_at < self.label_end <= self.label_known_at:
            raise ValueError("MST_811_CAUSAL_LABEL_HORIZON")
        if self.holding_end < self.decision_at:
            raise ValueError("MST_811_CAUSAL_HOLDING_HORIZON")

    @property
    def exposure_end(self) -> datetime:
        return max(self.label_end,self.label_known_at,self.holding_end)
