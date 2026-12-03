"""Synthetic entry-regime stratification; not a market classifier or historical authority."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from fractions import Fraction

from .replay import require_utc
from .synthetic_manifest849 import _id849, _hex849


class Regime1019(str, Enum):
    BULL = "BULL"
    BEAR = "BEAR"
    RANGE = "RANGE"
    VOLATILE = "VOLATILE"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class Protocol1019:
    revision: str
    definition_sha256: str
    frozen_utc: datetime
    synthetic_only: bool = True

    def __post_init__(self) -> None:
        require_utc(self.frozen_utc)
        if not _id849(self.revision) or not _hex849(self.definition_sha256,64):
            raise ValueError("MST_1019_FROZEN_REGIME_DEFINITION")
        if self.synthetic_only is not True:
            raise ValueError("MST_1019_SYNTHETIC_ONLY")
