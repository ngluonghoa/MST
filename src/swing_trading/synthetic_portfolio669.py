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
    _identifier, _positive,
)
from .vn_backtest_execution_fixture import VNAction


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


def _scope674(config: PortfolioConfig671, risk: BuyRisk670, cutoff: datetime) -> None:
    if (risk.order.plan.strategy, risk.currency_policy, risk.unit_multiplier) != (
            config.strategy, config.currency_policy, config.unit_multiplier):
        raise ValueError("MST_674_PORTFOLIO_SCOPE")
    if not config.frozen_utc <= risk.order.plan.frozen_utc <= risk.order.submitted_utc <= cutoff:
        raise ValueError("MST_674_PORTFOLIO_CLOCK")


@dataclass(frozen=True)
class PortfolioState674:
    config: PortfolioConfig671
    as_of: datetime
    cash: Fraction
    reservations: tuple[Reservation672, ...] = ()
    lots: tuple[PositionLot673, ...] = ()
    order_ids: tuple[str, ...] = ()
    alert_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        require_utc(self.as_of)
        if type(self.config) is not PortfolioConfig671 or self.as_of < self.config.frozen_utc:
            raise ValueError("MST_674_EXACT_PORTFOLIO_CLOCK")
        if type(self.cash) is not Fraction or self.cash < 0:
            raise ValueError("MST_674_NONNEGATIVE_EXACT_CASH")
        _inventory674(self)
        if self.cash != self.config.initial_cash - sum((x.acquisition_cost for x in self.lots), Fraction(0)):
            raise ValueError("MST_674_CASH_CONSERVATION")
        if self.cash_reserved > self.cash or self.total_risk > self.config.risk_limit:
            raise ValueError("MST_674_AGGREGATE_CASH_RISK")

    @property
    def cash_reserved(self) -> Fraction:
        return sum((x.cash_reserved for x in self.reservations), Fraction(0))

    @property
    def total_risk(self) -> Fraction:
        return sum((x.risk_reserved for x in self.reservations), Fraction(0)) + sum((x.reserved_risk for x in self.lots), Fraction(0))

    @property
    def available_cash(self) -> Fraction:
        return self.cash - self.cash_reserved


def _inventory674(state: PortfolioState674) -> None:
    for items, cls in ((state.reservations, Reservation672), (state.lots, PositionLot673)):
        if type(items) is not tuple or len(items) > 4096 or any(type(x) is not cls for x in items):
            raise ValueError("MST_674_BOUNDED_TYPED_INVENTORY")
    for ids in (state.order_ids, state.alert_ids):
        if type(ids) is not tuple or len(ids) > 8192 or any(not _identifier(x) for x in ids) or len(set(ids)) != len(ids):
            raise ValueError("MST_674_UNIQUE_HISTORY")
    if len(state.order_ids) != len(state.alert_ids):
        raise ValueError("MST_674_ORDER_ALERT_HISTORY_CARDINALITY")
    if len({x.risk.order.order_id for x in state.reservations}) != len(state.reservations):
        raise ValueError("MST_674_DUPLICATE_RESERVATION")
    if len({x.proof.fill.observation_id for x in state.lots}) != len(state.lots):
        raise ValueError("MST_674_REUSED_LIQUIDITY")
    _positions674(state)


def _positions674(state: PortfolioState674) -> None:
    quantities: dict[str, int] = {}
    risks: dict[str, BuyRisk670] = {}
    alert_orders: dict[str, str] = {}
    instruments: set[tuple[str, str]] = set()
    items: tuple[Reservation672 | PositionLot673, ...] = (*state.reservations, *state.lots)
    for item in items:
        risk = item.risk
        _scope674(state.config, risk, state.as_of)
        order = risk.order
        if order.order_id not in state.order_ids or order.alert_id not in state.alert_ids:
            raise ValueError("MST_674_UNREGISTERED_ORDER")
        if alert_orders.setdefault(order.alert_id, order.order_id) != order.order_id:
            raise ValueError("MST_674_ALERT_ORDER_CONFLICT")
        if risks.setdefault(order.order_id, risk) != risk:
            raise ValueError("MST_674_CONFLICTING_ORDER_TERMS")
        quantity = item.remaining if isinstance(item, Reservation672) else item.proof.fill.shares
        quantities[order.order_id] = quantities.get(order.order_id, 0) + quantity
        if quantities[order.order_id] > order.shares:
            raise ValueError("MST_674_ORDER_OVERALLOCATION")
        if isinstance(item, PositionLot673) and item.proof.cutoff > state.as_of:
            raise ValueError("MST_674_FUTURE_POSITION")
        instruments.add((order.instrument_id, order.venue))
    if len(instruments) > state.config.max_instruments:
        raise ValueError("MST_674_CONCURRENT_INSTRUMENT_LIMIT")


def initial_portfolio674(config: PortfolioConfig671) -> PortfolioState674:
    return PortfolioState674(config, config.frozen_utc, config.initial_cash)


def reserve_order675(state: PortfolioState674, risk: BuyRisk670) -> PortfolioState674:
    order = risk.order
    if order.submitted_utc < state.as_of:
        raise ValueError("MST_675_BACKDATED_RESERVATION")
    if order.order_id in state.order_ids or order.alert_id in state.alert_ids:
        raise ValueError("MST_675_ORDER_OR_ALERT_REUSE")
    reservation = Reservation672(risk, order.shares)
    return replace(state, as_of=order.submitted_utc,
                   reservations=state.reservations + (reservation,),
                   order_ids=state.order_ids + (order.order_id,),
                   alert_ids=state.alert_ids + (order.alert_id,))


def _reservation676(state: PortfolioState674, order_id: str) -> Reservation672:
    for r in state.reservations:
        if r.risk.order.order_id == order_id:
            return r
    raise ValueError("MST_676_OPEN_RESERVATION_REQUIRED")


def apply_buy676(state: PortfolioState674, proof: BuyProof669) -> PortfolioState674:
    if type(proof) is not BuyProof669 or proof.fill.event_utc < state.as_of:
        raise ValueError("MST_676_CAUSAL_PROOF")
    r = _reservation676(state, proof.order.order_id)
    if (proof.order, proof.terms, proof.remaining) != (r.risk.order, r.risk.terms, r.remaining):
        raise ValueError("MST_676_EXACT_RESERVATION")
    lot = PositionLot673(r.risk, proof)
    remaining = r.remaining - proof.fill.shares
    if lot.acquisition_cost > r.risk.cash_per_share * proof.fill.shares:
        raise ValueError("MST_676_COST_EXCEEDS_RESERVATION")
    updated = tuple(x for x in state.reservations if x != r)
    if remaining:
        updated += (Reservation672(r.risk, remaining),)
    return replace(state, as_of=proof.cutoff, cash=state.cash - lot.acquisition_cost,
                   reservations=updated, lots=state.lots + (lot,))


def release_order677(state: PortfolioState674, order_id: str, cutoff: datetime,
                     *, terminal: Terminal666 | None = None) -> PortfolioState674:
    require_utc(cutoff)
    if cutoff < state.as_of:
        raise ValueError("MST_677_BACKDATED_RELEASE")
    r = _reservation676(state, order_id)
    order = r.risk.order
    if terminal is None:
        if cutoff < order.expires_utc:
            raise ValueError("MST_677_EXPLICIT_TERMINAL_REQUIRED")
    else:
        if type(terminal) is not Terminal666 or terminal.order_id != order_id:
            raise ValueError("MST_677_EXACT_TERMINAL_SCOPE")
        if not max(state.as_of, order.submitted_utc) <= terminal.event_utc < order.expires_utc or terminal.known_utc > cutoff:
            raise ValueError("MST_677_CAUSAL_TERMINAL")
        if terminal.state is Lifecycle666.REJECTED and r.remaining != order.shares:
            raise ValueError("MST_677_REJECTED_AFTER_FILL")
    return replace(state, as_of=cutoff, reservations=tuple(x for x in state.reservations if x != r))


@dataclass(frozen=True)
class PortfolioReport678:
    cash: Fraction
    cash_reserved: Fraction
    available_cash: Fraction
    total_risk: Fraction
    positions: int
    open_orders: int
    digest: str
    decision: str = "NO_TRADE"
    live_action_eligible: bool = False


def _encode678(value: object) -> object:
    if isinstance(value, Fraction):
        return {"fraction": [value.numerator, value.denominator]}
    if isinstance(value, Decimal):
        return {"decimal": str(value)}
    if isinstance(value, datetime):
        return {"utc": value.isoformat()}
    raise TypeError("MST_678_UNSUPPORTED_DIGEST_TYPE")


def portfolio_report678(state: PortfolioState674) -> PortfolioReport678:
    if type(state) is not PortfolioState674:
        raise ValueError("MST_678_EXACT_PORTFOLIO_STATE")
    state.__post_init__()
    encoded = json.dumps(asdict(state), default=_encode678, sort_keys=True,
                         separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return PortfolioReport678(state.cash, state.cash_reserved, state.available_cash,
                              state.total_risk, len(state.lots), len(state.reservations),
                              sha256(encoded).hexdigest())
