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


def _allocation682(proof: SaleProof681, allocation: SaleAllocation680) -> None:
    release = allocation.release
    lot = release.lot
    matches = tuple(x for x in proof.inventory if x.acquisition.observation_id == allocation.acquisition_id)
    if len(matches) != 1:
        raise ValueError("MST_682_EXACT_ALLOCATION_INVENTORY")
    snapshot = matches[0]
    if snapshot != release.snapshot(snapshot.consumed_shares, proof.cutoff):
        raise ValueError("MST_682_RELEASE_SNAPSHOT_MISMATCH")
    if (lot.proof.fill.instrument_id, lot.proof.fill.venue, lot.proof.fill.strategy) != (
            proof.order.instrument_id, proof.order.venue, proof.order.plan.strategy):
        raise ValueError("MST_682_ALLOCATION_SCOPE")
    if release.release_session > proof.session.session_index or allocation.shares > lot.proof.fill.shares - snapshot.consumed_shares:
        raise ValueError("MST_682_SETTLED_ALLOCATION_LIMIT")


@dataclass(frozen=True)
class SaleRecord682:
    proof: SaleProof681
    allocations: tuple[SaleAllocation680, ...]
    releases: tuple[ShareRelease679, ...]

    def __post_init__(self) -> None:
        if type(self.proof) is not SaleProof681:
            raise ValueError("MST_682_EXACT_SALE_PROOF")
        if type(self.allocations) is not tuple or not 1 <= len(self.allocations) <= 4096:
            raise ValueError("MST_682_EXPLICIT_ALLOCATION_INVENTORY")
        if any(type(a) is not SaleAllocation680 for a in self.allocations):
            raise ValueError("MST_682_TYPED_ALLOCATIONS")
        if len({a.acquisition_id for a in self.allocations}) != len(self.allocations):
            raise ValueError("MST_682_DUPLICATE_ALLOCATIONS")
        if sum(a.shares for a in self.allocations) != self.proof.fill.shares:
            raise ValueError("MST_682_ALLOCATION_QUANTITY_CONSERVATION")
        _releases682(self)
        for a in self.allocations:
            _allocation682(self.proof, a)
        units = {(a.release.lot.risk.currency_policy, a.release.lot.risk.unit_multiplier) for a in self.allocations}
        if len(units) != 1 or self.proceeds < 0:
            raise ValueError("MST_682_EXACT_UNITS_NONNEGATIVE_PROCEEDS")

    @property
    def proceeds(self) -> Fraction:
        f = self.proof
        multiplier = Fraction(self.allocations[0].release.lot.risk.unit_multiplier)
        return fill_cash667(f.fill, f.terms, f.cutoff).cash_delta * multiplier

    @property
    def cost_basis(self) -> Fraction:
        return sum((a.cost for a in self.allocations), Fraction(0))

    @property
    def risk_released(self) -> Fraction:
        return sum((a.risk for a in self.allocations), Fraction(0))

    @property
    def net_pnl(self) -> Fraction:
        return self.proceeds - self.cost_basis


def _releases682(record: SaleRecord682) -> None:
    if type(record.releases) is not tuple or len(record.releases) > 4096 or any(type(r) is not ShareRelease679 for r in record.releases):
        raise ValueError("MST_682_TYPED_RELEASE_INVENTORY")
    mapping = {r.lot.proof.fill.observation_id: r for r in record.releases}
    if len(mapping) != len(record.releases) or set(mapping) != {x.acquisition.observation_id for x in record.proof.inventory}:
        raise ValueError("MST_682_EXACT_RELEASE_INVENTORY")
    for snapshot in record.proof.inventory:
        r = mapping[snapshot.acquisition.observation_id]
        if snapshot != r.snapshot(snapshot.consumed_shares, record.proof.cutoff):
            raise ValueError("MST_682_RELEASE_REVISION_SCOPE")
    if any(mapping.get(a.acquisition_id) != a.release for a in record.allocations):
        raise ValueError("MST_682_ALLOCATION_RELEASE_CONFLICT")


@dataclass(frozen=True)
class CashReleaseTerms683:
    sale: SaleRecord682
    revision: str
    release_session: int
    known_utc: datetime

    def __post_init__(self) -> None:
        require_utc(self.known_utc)
        if type(self.sale) is not SaleRecord682 or not _identifier(self.revision):
            raise ValueError("MST_683_EXACT_CASH_RELEASE_TERMS")
        if type(self.release_session) is not int or self.release_session < self.sale.proof.fill.session_index:
            raise ValueError("MST_683_EXPLICIT_CASH_RELEASE_SESSION")
        if self.known_utc < self.sale.proof.cutoff:
            raise ValueError("MST_683_CAUSAL_CASH_RELEASE_TERMS")


@dataclass(frozen=True)
class CashReceipt684:
    terms: CashReleaseTerms683
    session_index: int
    event_utc: datetime
    known_utc: datetime

    def __post_init__(self) -> None:
        require_utc(self.event_utc)
        require_utc(self.known_utc)
        if type(self.terms) is not CashReleaseTerms683:
            raise ValueError("MST_684_EXACT_CASH_TERMS")
        if type(self.session_index) is not int or self.session_index < self.terms.release_session:
            raise ValueError("MST_684_CASH_NOT_RELEASED")
        if not self.terms.known_utc <= self.event_utc <= self.known_utc:
            raise ValueError("MST_684_CAUSAL_CASH_RECEIPT")

    @property
    def proceeds(self) -> Fraction:
        return self.terms.sale.proceeds
