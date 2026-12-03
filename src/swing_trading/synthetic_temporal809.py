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
