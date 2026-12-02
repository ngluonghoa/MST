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


@dataclass(frozen=True)
class BuyRisk670:
    order: OrderIntent660
    terms: VenueTerms661
    known_utc: datetime
    currency_policy: str
    unit_multiplier: Decimal
    stop: Decimal
    target1: Decimal
    target2: Decimal

    def __post_init__(self) -> None:
        require_utc(self.known_utc)
        if type(self.order) is not OrderIntent660 or self.order.action is not VNAction.BUY:
            raise ValueError("MST_670_BUY_RISK_SCOPE")
        if type(self.terms) is not VenueTerms661 or not self.terms.permits(self.order, self.order.submitted_utc):
            raise ValueError("MST_670_DATED_ENTRY_TERMS")
        if not self.order.plan.frozen_utc <= self.known_utc <= self.order.submitted_utc:
            raise ValueError("MST_670_CAUSAL_RISK_PLAN")
        if not _identifier(self.currency_policy) or not _positive(self.unit_multiplier):
            raise ValueError("MST_670_EXPLICIT_UNITS")
        if not all(_positive(x) for x in (self.stop, self.target1, self.target2)):
            raise ValueError("MST_670_POSITIVE_LEVELS")
        if self.terms.sell_fee + self.terms.sell_tax >= 1:
            raise ValueError("MST_670_MODELED_EXIT_COST")
        if not self.stop < self.order.limit < self.target1 <= self.target2:
            raise ValueError("MST_670_ORDERED_LEVELS")
        if self.risk_per_share * self.order.shares > Fraction(self.order.plan.max_risk_cash):
            raise ValueError("MST_670_PLAN_RISK_EXCEEDED")

    @property
    def cash_per_share(self) -> Fraction:
        t = self.terms
        return (Fraction(self.order.limit) * (1 + Fraction(t.buy_fee))
                + Fraction(t.slippage_per_share)) * Fraction(self.unit_multiplier)

    @property
    def risk_per_share(self) -> Fraction:
        t = self.terms
        proceeds = (Fraction(self.stop) * (1 - Fraction(t.sell_fee) - Fraction(t.sell_tax))
                    - Fraction(t.slippage_per_share)) * Fraction(self.unit_multiplier)
        return self.cash_per_share - proceeds


@dataclass(frozen=True)
class PortfolioConfig671:
    account_id: str
    strategy: Strategy
    currency_policy: str
    unit_multiplier: Decimal
    frozen_utc: datetime
    initial_cash: Fraction
    risk_limit: Fraction
    max_instruments: int

    def __post_init__(self) -> None:
        require_utc(self.frozen_utc)
        if not _identifier(self.account_id) or not _identifier(self.currency_policy):
            raise ValueError("MST_671_EXPLICIT_ACCOUNT_UNITS")
        if type(self.strategy) is not Strategy or not _positive(self.unit_multiplier):
            raise ValueError("MST_671_EXPLICIT_STRATEGY_MULTIPLIER")
        if type(self.initial_cash) is not Fraction or type(self.risk_limit) is not Fraction:
            raise ValueError("MST_671_EXACT_CASH_RISK")
        if not 0 < self.risk_limit <= self.initial_cash:
            raise ValueError("MST_671_POSITIVE_LIMIT")
        if type(self.max_instruments) is not int or not 1 <= self.max_instruments <= 4096:
            raise ValueError("MST_671_EXPLICIT_CONCURRENCY")


@dataclass(frozen=True)
class Reservation672:
    risk: BuyRisk670
    remaining: int

    def __post_init__(self) -> None:
        if type(self.risk) is not BuyRisk670:
            raise ValueError("MST_672_EXACT_RISK")
        if type(self.remaining) is not int or not 0 < self.remaining <= self.risk.order.shares:
            raise ValueError("MST_672_REMAINING_QUANTITY")
        if self.remaining % self.risk.terms.lot:
            raise ValueError("MST_672_WHOLE_LOTS")

    @property
    def cash_reserved(self) -> Fraction:
        return self.risk.cash_per_share * self.remaining

    @property
    def risk_reserved(self) -> Fraction:
        return self.risk.risk_per_share * self.remaining


@dataclass(frozen=True)
class PositionLot673:
    risk: BuyRisk670
    proof: BuyProof669

    def __post_init__(self) -> None:
        if type(self.risk) is not BuyRisk670 or type(self.proof) is not BuyProof669:
            raise ValueError("MST_673_TYPED_POSITION_EVIDENCE")
        if (self.proof.order, self.proof.terms) != (self.risk.order, self.risk.terms):
            raise ValueError("MST_673_EXACT_ORDER_TERMS")
        if self.proof.fill.price <= self.risk.stop:
            raise ValueError("MST_673_ENTRY_AT_OR_BELOW_STOP")

    @property
    def acquisition_cost(self) -> Fraction:
        return -fill_cash667(self.proof.fill, self.proof.terms, self.proof.cutoff).cash_delta * Fraction(self.risk.unit_multiplier)

    @property
    def reserved_risk(self) -> Fraction:
        return self.risk.risk_per_share * self.proof.fill.shares
