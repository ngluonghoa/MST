"""§679–688 synthetic liquidation of a frozen buy-side portfolio; no real trade authority."""
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_execution659 import (
    OrderIntent660, VenueTerms661, SessionWindow662, Liquidity663,
    SimulatedFill665, SettlementLot668, simulate_settled_sell668, fill_cash667,
    _identifier,
)
from .synthetic_portfolio669 import PositionLot673, PortfolioState674, _encode678
from .vn_backtest_execution_fixture import VNAction


@dataclass(frozen=True)
class ShareRelease679:
    lot: PositionLot673
    revision: str
    release_session: int
    known_utc: datetime

    def __post_init__(self) -> None:
        require_utc(self.known_utc)
        if type(self.lot) is not PositionLot673 or not _identifier(self.revision):
            raise ValueError("MST_679_EXACT_LOT_RELEASE")
        if type(self.release_session) is not int or self.release_session < self.lot.proof.fill.session_index:
            raise ValueError("MST_679_EXPLICIT_RELEASE_SESSION")
        if self.known_utc < self.lot.proof.cutoff:
            raise ValueError("MST_679_CAUSAL_RELEASE_EVIDENCE")

    def snapshot(self, consumed: int, cutoff: datetime) -> SettlementLot668:
        return SettlementLot668(self.lot.proof.fill, self.release_session,
                                self.known_utc, consumed, cutoff)


@dataclass(frozen=True)
class SaleAllocation680:
    release: ShareRelease679
    shares: int

    def __post_init__(self) -> None:
        if type(self.release) is not ShareRelease679:
            raise ValueError("MST_680_EXACT_RELEASE")
        if type(self.shares) is not int or not 0 < self.shares <= self.release.lot.proof.fill.shares:
            raise ValueError("MST_680_EXPLICIT_ALLOCATION_QUANTITY")

    @property
    def acquisition_id(self) -> str:
        return self.release.lot.proof.fill.observation_id

    @property
    def cost(self) -> Fraction:
        lot = self.release.lot
        return lot.acquisition_cost * Fraction(self.shares, lot.proof.fill.shares)

    @property
    def risk(self) -> Fraction:
        return self.release.lot.risk.risk_per_share * self.shares


@dataclass(frozen=True)
class SaleProof681:
    order: OrderIntent660
    terms: VenueTerms661
    session: SessionWindow662
    inventory: tuple[SettlementLot668, ...]
    quotes: tuple[Liquidity663, ...]
    cutoff: datetime
    remaining: int
    complete_inventory: bool
    fill: SimulatedFill665

    def __post_init__(self) -> None:
        if type(self.order) is not OrderIntent660 or self.order.action is not VNAction.EXIT_LONG_SELL:
            raise ValueError("MST_681_SELL_PROOF_SCOPE")
        if type(self.terms) is not VenueTerms661 or type(self.session) is not SessionWindow662:
            raise ValueError("MST_681_EXACT_TERMS_SESSION")
        if type(self.quotes) is not tuple or len(self.quotes) > 4096 or any(type(q) is not Liquidity663 for q in self.quotes):
            raise ValueError("MST_681_TYPED_QUOTE_INVENTORY")
        expected = simulate_settled_sell668(self.order, self.terms, self.session,
                                            self.inventory, self.quotes, self.cutoff,
                                            remaining=self.remaining, complete_inventory=self.complete_inventory)
        if type(self.fill) is not SimulatedFill665 or expected is None or self.fill != expected:
            raise ValueError("MST_681_EXACT_RECOMPUTED_SETTLED_FILL")
