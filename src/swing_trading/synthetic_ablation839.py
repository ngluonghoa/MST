"""§839–848 matched synthetic A/B/C ablation, no real performance or trade authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_portfolio669 import _encode678
from .synthetic_universe829 import Instrument829


def _id839(value: str) -> bool:
    return type(value) is str and bool(value.strip()) and len(value)<=256


@dataclass(frozen=True)
class Opportunity839:
    case_id: str
    instrument: Instrument829
    decision_at: datetime
    label_end: datetime
    label_known_at: datetime
    target: bool
    source_snapshot: str

    def __post_init__(self) -> None:
        if type(self.instrument) is not Instrument829 or not _id839(self.case_id):
            raise ValueError("MST_839_EXACT_OPPORTUNITY")
        self.instrument.__post_init__()
        for at in (self.decision_at,self.label_end,self.label_known_at):
            require_utc(at)
        if not self.decision_at<self.label_end<=self.label_known_at:
            raise ValueError("MST_839_CAUSAL_LABEL")
        if type(self.target) is not bool or not _id839(self.source_snapshot):
            raise ValueError("MST_839_EXACT_LABEL_AND_SOURCE")

class Mode840(str, Enum):
    A_M30 = "A_M30"
    B_M15 = "B_M15"
    C_M15_ARMED_M5 = "C_M15_ARMED_M5"


@dataclass(frozen=True)
class Workload840:
    cases: tuple[Opportunity839,...]
    report_at: datetime
    label_policy: str
    source_policy: str
    cost_policy: str

    def __post_init__(self) -> None:
        require_utc(self.report_at)
        if not all(_id839(x) for x in (self.label_policy,self.source_policy,self.cost_policy)):
            raise ValueError("MST_840_EXACT_SHARED_POLICIES")
        if type(self.cases) is not tuple or not 1<=len(self.cases)<=8192:
            raise ValueError("MST_840_BOUNDED_WORKLOAD")
        for case in self.cases:
            if type(case) is not Opportunity839:
                raise ValueError("MST_840_EXACT_CASE")
            case.__post_init__()
        if len({c.case_id for c in self.cases})!=len(self.cases):
            raise ValueError("MST_840_UNIQUE_CASE_ID")
        if any(c.label_known_at>self.report_at for c in self.cases):
            raise ValueError("MST_840_LABEL_NOT_YET_OBSERVED")
