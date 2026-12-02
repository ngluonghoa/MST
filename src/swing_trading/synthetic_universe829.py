"""§829–838 synthetic point-in-time universe and regime evidence; no source/trade authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_portfolio669 import _encode678


def _id829(value: str) -> bool:
    return type(value) is str and bool(value.strip()) and len(value)<=256


@dataclass(frozen=True, order=True)
class Instrument829:
    instrument_id: str
    venue: str

    def __post_init__(self) -> None:
        if not _id829(self.instrument_id) or not _id829(self.venue):
            raise ValueError("MST_829_EXACT_INSTRUMENT_IDENTITY")
