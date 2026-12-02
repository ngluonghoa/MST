"""§729–738 synthetic multi-session buy matching; no market or execution authority."""
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_execution659 import (
    OrderIntent660, VenueTerms661, SessionWindow662, Liquidity663,
    SimulatedFill665, Terminal666, Lifecycle666, OrderState666,
    _eligible664, simulate_fill665, reconcile_order666, _identifier,
)
from .synthetic_portfolio669 import PortfolioState674, BuyProof669, apply_buy676, release_order677, _encode678
from .vn_backtest_execution_fixture import VNAction


@dataclass(frozen=True)
class SessionEvidence729:
    session: SessionWindow662
    terms: VenueTerms661
    observations: tuple[Liquidity663, ...]
    observed_through: datetime
    revision: str

    def __post_init__(self) -> None:
        require_utc(self.observed_through)
        if type(self.session) is not SessionWindow662 or type(self.terms) is not VenueTerms661:
            raise ValueError("MST_729_TYPED_SESSION_TERMS")
        if not _identifier(self.revision) or self.session.venue != self.terms.venue:
            raise ValueError("MST_729_EXACT_SESSION_SCOPE")
        self.session.__post_init__()
        self.terms.__post_init__()
        if not self.session.opened_utc <= self.observed_through <= self.session.closed_utc:
            raise ValueError("MST_729_EXPLICIT_COVERAGE_CLOCK")
        _observations729(self)


def _observations729(e: SessionEvidence729) -> None:
    if type(e.observations) is not tuple or len(e.observations) > 4096:
        raise ValueError("MST_729_BOUNDED_OBSERVATIONS")
    seen: set[str] = set()
    for q in e.observations:
        if type(q) is not Liquidity663:
            raise ValueError("MST_729_TYPED_OBSERVATION")
        q.__post_init__()
        if q.observation_id in seen or (q.venue,q.session_index) != (e.session.venue,e.session.session_index):
            raise ValueError("MST_729_UNIQUE_SESSION_OBSERVATION")
        if not e.session.opened_utc <= q.event_utc < e.session.closed_utc or q.known_utc > e.observed_through:
            raise ValueError("MST_729_CAUSAL_COVERAGE")
        seen.add(q.observation_id)

