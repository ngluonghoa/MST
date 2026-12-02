"""§689–698 frozen synthetic corporate-action and equity accounting; no trade authority."""
from dataclasses import dataclass, replace, asdict
from datetime import datetime, timedelta
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_execution659 import _identifier
from .synthetic_portfolio669 import _encode678
from .synthetic_portfolio_sales679 import PortfolioLiquidation685


@dataclass(frozen=True)
class Action689:
    action_id: str
    revision: str
    instrument_id: str
    venue: str
    effective_utc: datetime
    known_utc: datetime
    split_ratio: Fraction | None = None
    cash_per_share: Fraction | None = None
    synthetic_only: bool = True

    def __post_init__(self) -> None:
        require_utc(self.effective_utc)
        require_utc(self.known_utc)
        if not all(_identifier(x) for x in (self.action_id, self.revision, self.instrument_id)):
            raise ValueError("MST_689_ACTION_IDENTITY")
        if self.venue not in {"HOSE", "HNX", "UPCOM"} or self.known_utc < self.effective_utc:
            raise ValueError("MST_689_SCOPE_CLOCK")
        if self.synthetic_only is not True or (self.split_ratio is None) == (self.cash_per_share is None):
            raise ValueError("MST_689_EXPLICIT_SYNTHETIC_ACTION_KIND")
        value = self.split_ratio if self.split_ratio is not None else self.cash_per_share
        if type(value) is not Fraction or value <= 0:
            raise ValueError("MST_689_POSITIVE_EXACT_ACTION_VALUE")

