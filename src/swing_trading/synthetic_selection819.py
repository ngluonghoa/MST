"""§819–828 synthetic candidate comparison and holdout evidence, never trade authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_portfolio669 import _encode678
from .synthetic_temporal809 import Selection817


def _digest819(value: object) -> str:
    raw = json.dumps(value,default=_encode678,sort_keys=True,separators=(",",":"))
    return sha256(raw.encode("utf-8")).hexdigest()


def _id819(value: str) -> bool:
    return type(value) is str and bool(value.strip()) and len(value)<=256


@dataclass(frozen=True)
class Candidate819:
    candidate_id: str
    parameters: tuple[tuple[str,Fraction],...]

    def __post_init__(self) -> None:
        if not _id819(self.candidate_id):
            raise ValueError("MST_819_EXACT_CANDIDATE_ID")
        if type(self.parameters) is not tuple or not 1<=len(self.parameters)<=128:
            raise ValueError("MST_819_BOUNDED_PARAMETERS")
        for pair in self.parameters:
            if type(pair) is not tuple or len(pair)!=2 or not _id819(pair[0]) or type(pair[1]) is not Fraction:
                raise ValueError("MST_819_EXACT_PARAMETER")
        keys = tuple(k for k,_ in self.parameters)
        if keys!=tuple(sorted(set(keys))):
            raise ValueError("MST_819_CANONICAL_UNIQUE_PARAMETERS")

    @property
    def digest(self) -> str:
        return _digest819(asdict(self))

@dataclass(frozen=True)
class Family820:
    selection: Selection817
    candidates: tuple[Candidate819,...]
    declared_at: datetime
    objective: str = "MAX_MEAN_SYNTHETIC_NET_R"

    def __post_init__(self) -> None:
        require_utc(self.declared_at)
        if type(self.selection) is not Selection817:
            raise ValueError("MST_820_EXACT_SELECTION")
        self.selection.__post_init__()
        if self.declared_at>self.selection.plan.development.start:
            raise ValueError("MST_820_FAMILY_BEFORE_DEVELOPMENT")
        if self.objective!="MAX_MEAN_SYNTHETIC_NET_R":
            raise ValueError("MST_820_EXPLICIT_OBJECTIVE")
        _candidates820(self)

    @property
    def digest(self) -> str:
        return _digest819((tuple(asdict(c) for c in self.candidates),
                           self.declared_at,self.objective))


def _candidates820(family: Family820) -> None:
    if type(family.candidates) is not tuple or not 1<=len(family.candidates)<=4096:
        raise ValueError("MST_820_BOUNDED_FAMILY")
    for c in family.candidates:
        if type(c) is not Candidate819:
            raise ValueError("MST_820_EXACT_CANDIDATE")
        c.__post_init__()
    if tuple(c.candidate_id for c in family.candidates)!=family.selection.candidate_ids:
        raise ValueError("MST_820_EXACT_CANDIDATE_INVENTORY")
    if len({c.parameters for c in family.candidates})!=len(family.candidates):
        raise ValueError("MST_820_DISTINCT_PARAMETER_CONFIGURATIONS")

def _sha821(value: str) -> bool:
    return type(value) is str and len(value)==64 and all(c in "0123456789abcdef" for c in value)


@dataclass(frozen=True)
class Score821:
    candidate_digest: str
    sample_id: str
    net_r: Fraction
    known_at: datetime
    synthetic_only: bool = True

    def __post_init__(self) -> None:
        require_utc(self.known_at)
        if not _sha821(self.candidate_digest) or not _id819(self.sample_id):
            raise ValueError("MST_821_EXACT_SCORE_IDENTITY")
        if type(self.net_r) is not Fraction or self.synthetic_only is not True:
            raise ValueError("MST_821_EXACT_SYNTHETIC_OUTCOME")
