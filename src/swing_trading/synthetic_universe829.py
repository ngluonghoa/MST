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

class Listing830(str, Enum):
    LISTED = "LISTED"
    SUSPENDED = "SUSPENDED"
    DELISTED = "DELISTED"
    NOT_LISTED = "NOT_LISTED"


@dataclass(frozen=True)
class ListingEvent830:
    instrument: Instrument829
    symbol: str
    state: Listing830
    effective_at: datetime
    known_at: datetime
    revision_id: str

    def __post_init__(self) -> None:
        if type(self.instrument) is not Instrument829 or type(self.state) is not Listing830:
            raise ValueError("MST_830_EXACT_LISTING_EVENT")
        self.instrument.__post_init__()
        require_utc(self.effective_at)
        require_utc(self.known_at)
        if not _id829(self.symbol) or not _id829(self.revision_id):
            raise ValueError("MST_830_EXACT_REVISION_AND_SYMBOL")
