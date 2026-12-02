"""§669–678 synthetic buy-side portfolio lifecycle; never account or trading authority."""
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from .contracts import Strategy
from .replay import require_utc
from .synthetic_execution659 import (
    OrderIntent660, VenueTerms661, SessionWindow662, Liquidity663,
    SimulatedFill665, simulate_fill665, fill_cash667, Terminal666, Lifecycle666,
    VNAction, _identifier, _positive,
)


@dataclass(frozen=True)
class BuyProof669:
    order: OrderIntent660
    terms: VenueTerms661
    session: SessionWindow662
    quotes: tuple[Liquidity663, ...]
    cutoff: datetime
    remaining: int
    complete_inventory: bool
    fill: SimulatedFill665

    def __post_init__(self) -> None:
        if type(self.order) is not OrderIntent660 or self.order.action is not VNAction.BUY:
            raise ValueError("MST_669_BUY_PROOF_SCOPE")
        if type(self.terms) is not VenueTerms661 or type(self.session) is not SessionWindow662:
            raise ValueError("MST_669_EXACT_TERMS_SESSION")
        expected = simulate_fill665(self.order, self.terms, self.session, self.quotes,
                                    self.cutoff, remaining=self.remaining,
                                    complete_inventory=self.complete_inventory)
        if type(self.fill) is not SimulatedFill665 or expected is None or self.fill != expected:
            raise ValueError("MST_669_EXACT_RECOMPUTED_FILL")
