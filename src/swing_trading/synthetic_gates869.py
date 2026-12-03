"""§869–878 synthetic BT registry and evidence gate preview; no authority elevation."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from hashlib import sha256
from fractions import Fraction

from .replay import require_utc
from .synthetic_manifest849 import Manifest854, _id849, _hex849, _digest849


class Case869(str, Enum):
    BT01 = "BT-01"
    BT02 = "BT-02"
    BT03 = "BT-03"
    BT04 = "BT-04"
    BT05 = "BT-05"
    BT06 = "BT-06"
    BT07 = "BT-07"
    BT08 = "BT-08"
    BT09 = "BT-09"
    BT10 = "BT-10"
    BT11 = "BT-11"
    BT12 = "BT-12"
    BT13 = "BT-13"
    BT14 = "BT-14"
    BT15 = "BT-15"
    BT16 = "BT-16"


_CASE_SCOPES869 = (
    "CAUSAL_CLOCK", "CAUSAL_PIVOT", "CACHE_PARITY", "POINT_IN_TIME_SOURCE",
    "MISSING_DATA", "EVENT_LABELS", "EXECUTABLE_FILL", "DATED_COST_AND_RISK",
    "STRATEGY_AND_CAPITAL", "TEMPORAL_ISOLATION", "PARAMETER_FREEZE",
    "REPRODUCIBILITY", "TIMEFRAME_ABLATION", "REAL_DATA_COVERAGE",
    "AFTER_COST_ROBUSTNESS", "HOLDOUT_FORWARD_RELEASE",
)


def scope869(case: Case869) -> str:
    if type(case) is not Case869:
        raise ValueError("MST_869_REGISTERED_CASE_REQUIRED")
    return _CASE_SCOPES869[tuple(Case869).index(case)]

def _bytes870(value: bytes) -> bool:
    return type(value) is bytes and 1 <= len(value) <= 1048576


@dataclass(frozen=True)
class Fixture870:
    case: Case869
    fixture_id: str
    input_bytes: bytes
    expected_bytes: bytes

    def __post_init__(self) -> None:
        scope869(self.case)
        if not _id849(self.fixture_id):
            raise ValueError("MST_870_EXACT_FIXTURE_ID")
        if not _bytes870(self.input_bytes) or not _bytes870(self.expected_bytes):
            raise ValueError("MST_870_IMMUTABLE_FIXTURE_BYTES")

    @property
    def key(self) -> tuple[str, str]:
        return self.case.value, self.fixture_id

    @property
    def digest(self) -> str:
        return _digest849((self.key, sha256(self.input_bytes).hexdigest(),
                           sha256(self.expected_bytes).hexdigest()))
