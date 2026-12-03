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

@dataclass(frozen=True)
class Observation1020:
    protocol_revision: str
    evidence_id: str
    start: datetime
    end: datetime
    known_utc: datetime
    regime: Regime1019

    def __post_init__(self) -> None:
        for at in (self.start,self.end,self.known_utc):
            require_utc(at)
        if not _id849(self.protocol_revision) or not _id849(self.evidence_id):
            raise ValueError("MST_1020_EXACT_REGIME_ID")
        if not self.known_utc <= self.start < self.end:
            raise ValueError("MST_1020_CAUSAL_VALIDITY")
        if type(self.regime) is not Regime1019 or self.regime is Regime1019.UNKNOWN:
            raise ValueError("MST_1020_EXPLICIT_CLASSIFICATION")
