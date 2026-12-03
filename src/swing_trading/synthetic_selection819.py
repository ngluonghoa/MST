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
