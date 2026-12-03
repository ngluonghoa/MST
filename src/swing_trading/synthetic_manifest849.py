"""§849–858 reproducible synthetic experiment envelope; no historical or release authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_portfolio669 import _encode678


def _id849(value: str) -> bool:
    return type(value) is str and bool(value.strip()) and len(value)<=256


def _hex849(value: str, size: int) -> bool:
    return type(value) is str and len(value)==size and all(c in "0123456789abcdef" for c in value)


def _digest849(value: object) -> str:
    return sha256(json.dumps(value,default=_encode678,sort_keys=True,
                             separators=(",",":")).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Run849:
    experiment_id: str
    run_id: str
    code_sha: str
    created_at: datetime

    def __post_init__(self) -> None:
        require_utc(self.created_at)
        if not _id849(self.experiment_id) or not _id849(self.run_id):
            raise ValueError("MST_849_EXACT_RUN_ID")
        if not _hex849(self.code_sha,40):
            raise ValueError("MST_849_EXACT_CODE_SHA")

@dataclass(frozen=True)
class Versions850:
    detector: str
    rule: str
    variant: str
    parameters: str
    features: str
    calendar: str
    label: str
    fill: str
    slippage: str
    fee: str
    tax: str
    settlement: str
    revision_policy: str

    def __post_init__(self) -> None:
        if not all(_id849(v) for v in asdict(self).values()):
            raise ValueError("MST_850_EXPLICIT_COMPONENT_VERSIONS")
        if self.revision_policy!="AS_KNOWN_AT_DECISION":
            raise ValueError("MST_850_CAUSAL_REVISION_POLICY")
