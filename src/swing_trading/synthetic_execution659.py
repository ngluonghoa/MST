"""§659–668 offline synthetic execution contracts; never broker or trade authority."""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum
from fractions import Fraction

from .contracts import Strategy
from .replay import require_utc
from .vn_backtest_execution_fixture import VNAction


def _positive(value: Decimal) -> bool:
    return type(value) is Decimal and value.is_finite() and value > 0


def _nonnegative(value: Decimal) -> bool:
    return _positive(value) or (type(value) is Decimal and value.is_finite() and value == 0)


def _identifier(value: str) -> bool:
    return type(value) is str and 0 < len(value.strip()) <= 128


@dataclass(frozen=True)
class SimulationPlan659:
    strategy: Strategy
    revision: str
    frozen_utc: datetime
    holding_sessions: int
    max_risk_cash: Decimal
    synthetic_only: bool = True

    def __post_init__(self) -> None:
        require_utc(self.frozen_utc)
        if type(self.strategy) is not Strategy or not _identifier(self.revision):
            raise ValueError("MST_659_PLAN_ID")
        if type(self.holding_sessions) is not int:
            raise ValueError("MST_659_HORIZON_TYPE")
        lower, upper = (3, 10) if self.strategy is Strategy.SHORT else (10, 60)
        if not lower <= self.holding_sessions <= upper or not _positive(self.max_risk_cash):
            raise ValueError("MST_659_EXPLICIT_STRATEGY_POLICY")
        if self.synthetic_only is not True:
            raise ValueError("MST_659_SYNTHETIC_ONLY")

    @property
    def action_eligible(self) -> bool:
        return False

@dataclass(frozen=True)
class OrderIntent660:
    plan: SimulationPlan659
    instrument_id: str
    venue: str
    alert_id: str
    order_id: str
    action: VNAction
    alert_utc: datetime
    submitted_utc: datetime
    expires_utc: datetime
    shares: int
    limit: Decimal

    def __post_init__(self) -> None:
        for t in (self.alert_utc, self.submitted_utc, self.expires_utc):
            require_utc(t)
        if type(self.plan) is not SimulationPlan659 or type(self.action) is not VNAction:
            raise ValueError("MST_660_EXACT_PLAN_AND_ACTION")
        if not all(_identifier(x) for x in (self.instrument_id, self.alert_id, self.order_id)):
            raise ValueError("MST_660_EXPLICIT_IDS")
        if self.venue not in ("HOSE", "HNX", "UPCOM"):
            raise ValueError("MST_660_EXPLICIT_VENUE")
        if not self.plan.frozen_utc <= self.alert_utc <= self.submitted_utc < self.expires_utc:
            raise ValueError("MST_660_CAUSAL_ORDER_CLOCK")
        if type(self.shares) is not int or self.shares <= 0 or not _positive(self.limit):
            raise ValueError("MST_660_EXPLICIT_SIZE_LIMIT")

@dataclass(frozen=True)
class VenueTerms661:
    venue: str
    revision: str
    known_utc: datetime
    effective_from: datetime
    effective_until: datetime
    lot: int
    tick: Decimal
    lower: Decimal
    upper: Decimal
    buy_fee: Decimal
    sell_fee: Decimal
    sell_tax: Decimal
    slippage_per_share: Decimal

    def __post_init__(self) -> None:
        for t in (self.known_utc, self.effective_from, self.effective_until):
            require_utc(t)
        if self.venue not in ("HOSE", "HNX", "UPCOM") or not _identifier(self.revision):
            raise ValueError("MST_661_EXACT_RULE_SCOPE")
        if not self.effective_from < self.effective_until:
            raise ValueError("MST_661_DATED_TERMS")
        if type(self.lot) is not int or self.lot <= 0:
            raise ValueError("MST_661_EXPLICIT_LOT")
        if not all(_positive(x) for x in (self.tick, self.lower, self.upper)) or self.lower > self.upper:
            raise ValueError("MST_661_TICK_BAND")
        if not all(_nonnegative(x) and x < 1 for x in (self.buy_fee, self.sell_fee, self.sell_tax)):
            raise ValueError("MST_661_EXPLICIT_RATES")
        if not _nonnegative(self.slippage_per_share):
            raise ValueError("MST_661_EXPLICIT_SLIPPAGE")

    def permits(self, order: OrderIntent660, at: datetime) -> bool:
        require_utc(at)
        return (self.venue == order.venue and self.known_utc <= at
                and self.effective_from <= at < self.effective_until
                and order.shares % self.lot == 0 and self.price_valid(order.limit))

    def price_valid(self, price: Decimal) -> bool:
        return _positive(price) and self.lower <= price <= self.upper and price % self.tick == 0

@dataclass(frozen=True)
class SessionWindow662:
    venue: str
    calendar_revision: str
    session_index: int
    known_utc: datetime
    opened_utc: datetime
    closed_utc: datetime
    matching_allowed: bool

    def __post_init__(self) -> None:
        for t in (self.known_utc, self.opened_utc, self.closed_utc):
            require_utc(t)
        if self.venue not in ("HOSE", "HNX", "UPCOM") or not _identifier(self.calendar_revision):
            raise ValueError("MST_662_CALENDAR_SCOPE")
        if type(self.session_index) is not int or self.session_index < 0:
            raise ValueError("MST_662_SESSION_INDEX")
        if self.opened_utc >= self.closed_utc or type(self.matching_allowed) is not bool:
            raise ValueError("MST_662_EXPLICIT_WINDOW")

    def permits(self, venue: str, event: datetime, cutoff: datetime) -> bool:
        require_utc(event)
        require_utc(cutoff)
        return (self.venue == venue and self.matching_allowed and self.known_utc <= event
                and self.opened_utc <= event < self.closed_utc and event <= cutoff)

@dataclass(frozen=True)
class Liquidity663:
    observation_id: str
    instrument_id: str
    venue: str
    action: VNAction
    event_utc: datetime
    known_utc: datetime
    session_index: int
    price: Decimal
    available_shares: int

    def __post_init__(self) -> None:
        require_utc(self.event_utc)
        require_utc(self.known_utc)
        if not _identifier(self.observation_id) or not _identifier(self.instrument_id):
            raise ValueError("MST_663_EXPLICIT_OBSERVATION_ID")
        if self.venue not in ("HOSE", "HNX", "UPCOM") or type(self.action) is not VNAction:
            raise ValueError("MST_663_EXPLICIT_SCOPE")
        if self.event_utc > self.known_utc or not _positive(self.price):
            raise ValueError("MST_663_CAUSAL_PRICE")
        if type(self.session_index) is not int or self.session_index < 0:
            raise ValueError("MST_663_SESSION_INDEX")
        if type(self.available_shares) is not int or self.available_shares < 0:
            raise ValueError("MST_663_EXPLICIT_LIQUIDITY")

def _eligible664(order: OrderIntent660, terms: VenueTerms661, session: SessionWindow662,
                 quote: Liquidity663, cutoff: datetime) -> bool:
    if (quote.instrument_id, quote.venue, quote.action) != (order.instrument_id, order.venue, order.action):
        return False
    if not order.submitted_utc <= quote.event_utc < order.expires_utc or quote.known_utc > cutoff:
        return False
    if quote.session_index != session.session_index or not session.permits(quote.venue, quote.event_utc, cutoff):
        return False
    if not terms.permits(order, quote.event_utc) or not terms.price_valid(quote.price):
        return False
    if quote.available_shares < terms.lot:
        return False
    if order.action is VNAction.BUY:
        return quote.price <= order.limit
    return quote.price >= order.limit


def next_liquidity664(order: OrderIntent660, terms: VenueTerms661, session: SessionWindow662,
                      quotes: tuple[Liquidity663, ...], cutoff: datetime, *,
                      complete_inventory: bool) -> Liquidity663 | None:
    require_utc(cutoff)
    if type(complete_inventory) is not bool or type(quotes) is not tuple or len(quotes) > 4096:
        raise ValueError("MST_664_BOUNDED_EXPLICIT_INVENTORY")
    if any(type(q) is not Liquidity663 for q in quotes):
        raise ValueError("MST_664_EXACT_OBSERVATIONS")
    if len({q.observation_id for q in quotes}) != len(quotes):
        raise ValueError("MST_664_DUPLICATE_OBSERVATION")
    if not complete_inventory:
        return None
    eligible = sorted((q for q in quotes if _eligible664(order, terms, session, q, cutoff)),
                      key=lambda q: q.event_utc)
    if not eligible:
        return None
    if len(eligible) > 1 and eligible[0].event_utc == eligible[1].event_utc:
        return None
    return eligible[0]

@dataclass(frozen=True)
class SimulatedFill665:
    order_id: str
    observation_id: str
    instrument_id: str
    venue: str
    strategy: Strategy
    action: VNAction
    event_utc: datetime
    known_utc: datetime
    session_index: int
    shares: int
    price: Decimal
    terms_revision: str

    @property
    def externally_verified_fill(self) -> bool:
        return False


def simulate_fill665(order: OrderIntent660, terms: VenueTerms661, session: SessionWindow662,
                     quotes: tuple[Liquidity663, ...], cutoff: datetime, *,
                     remaining: int, complete_inventory: bool) -> SimulatedFill665 | None:
    if type(remaining) is not int or not 0 <= remaining <= order.shares or remaining % terms.lot:
        raise ValueError("MST_665_EXACT_REMAINING_LOTS")
    if remaining == 0:
        return None
    q = next_liquidity664(order, terms, session, quotes, cutoff,
                          complete_inventory=complete_inventory)
    if q is None:
        return None
    quantity = min(remaining, q.available_shares // terms.lot * terms.lot)
    return SimulatedFill665(order.order_id, q.observation_id, order.instrument_id,
                            order.venue, order.plan.strategy, order.action, q.event_utc,
                            q.known_utc, q.session_index, quantity, q.price, terms.revision)

class Lifecycle666(str, Enum):
    OPEN = "OPEN"
    PARTIAL = "PARTIAL"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"


@dataclass(frozen=True)
class Terminal666:
    order_id: str
    state: Lifecycle666
    event_utc: datetime
    known_utc: datetime
    reason: str

    def __post_init__(self) -> None:
        require_utc(self.event_utc)
        require_utc(self.known_utc)
        if not _identifier(self.order_id) or not _identifier(self.reason):
            raise ValueError("MST_666_TERMINAL_ID_REASON")
        if self.state not in (Lifecycle666.CANCELLED, Lifecycle666.REJECTED) or type(self.state) is not Lifecycle666:
            raise ValueError("MST_666_EXPLICIT_TERMINAL_STATE")
        if self.event_utc > self.known_utc:
            raise ValueError("MST_666_TERMINAL_CLOCK")


@dataclass(frozen=True)
class OrderState666:
    state: Lifecycle666
    filled: int
    remaining: int
    decision: str = "NO_TRADE"


def _fill_scope666(order: OrderIntent660, fill: SimulatedFill665, cutoff: datetime) -> None:
    if type(fill) is not SimulatedFill665:
        raise ValueError("MST_666_TYPED_FILL")
    if (fill.order_id, fill.instrument_id, fill.venue, fill.strategy, fill.action) != (
            order.order_id, order.instrument_id, order.venue, order.plan.strategy, order.action):
        raise ValueError("MST_666_FILL_SCOPE")
    if not order.submitted_utc <= fill.event_utc < order.expires_utc or not fill.event_utc <= fill.known_utc <= cutoff:
        raise ValueError("MST_666_FILL_CLOCK")
    if type(fill.shares) is not int or fill.shares <= 0 or not _identifier(fill.observation_id):
        raise ValueError("MST_666_FILL_QUANTITY_ID")
    if not _positive(fill.price) or not _identifier(fill.terms_revision):
        raise ValueError("MST_666_FILL_PRICE_TERMS")


def reconcile_order666(order: OrderIntent660, fills: tuple[SimulatedFill665, ...],
                       cutoff: datetime, *, terminal: Terminal666 | None = None) -> OrderState666:
    require_utc(cutoff)
    if cutoff < order.submitted_utc or type(fills) is not tuple or len(fills) > 4096:
        raise ValueError("MST_666_ORDER_NOT_VISIBLE_OR_INVENTORY")
    for f in fills:
        _fill_scope666(order, f, cutoff)
    if len({f.observation_id for f in fills}) != len(fills):
        raise ValueError("MST_666_REUSED_LIQUIDITY")
    if any(a.event_utc >= b.event_utc for a, b in zip(fills, fills[1:])):
        raise ValueError("MST_666_STRICT_FILL_ORDER")
    quantity = sum(f.shares for f in fills)
    if quantity > order.shares:
        raise ValueError("MST_666_OVERFILL")
    if terminal is not None:
        return _terminal666(order, fills, cutoff, terminal, quantity)
    state = Lifecycle666.OPEN
    if quantity == order.shares:
        state = Lifecycle666.FILLED
    elif cutoff >= order.expires_utc:
        state = Lifecycle666.EXPIRED
    elif quantity:
        state = Lifecycle666.PARTIAL
    return OrderState666(state, quantity, order.shares - quantity)


def _terminal666(order: OrderIntent660, fills: tuple[SimulatedFill665, ...], cutoff: datetime,
                 terminal: Terminal666, quantity: int) -> OrderState666:
    if type(terminal) is not Terminal666 or terminal.order_id != order.order_id:
        raise ValueError("MST_666_TERMINAL_SCOPE")
    if not order.submitted_utc <= terminal.event_utc < order.expires_utc or terminal.known_utc > cutoff:
        raise ValueError("MST_666_TERMINAL_CAUSALITY")
    if any(f.event_utc >= terminal.event_utc for f in fills) or quantity == order.shares:
        raise ValueError("MST_666_TERMINAL_FILL_CONFLICT")
    if terminal.state is Lifecycle666.REJECTED and quantity:
        raise ValueError("MST_666_REJECTED_AFTER_FILL")
    return OrderState666(terminal.state, quantity, order.shares - quantity)

@dataclass(frozen=True)
class FillCash667:
    gross: Fraction
    commission: Fraction
    tax: Fraction
    slippage: Fraction
    cash_delta: Fraction


def fill_cash667(fill: SimulatedFill665, terms: VenueTerms661, cutoff: datetime) -> FillCash667:
    require_utc(cutoff)
    if type(fill) is not SimulatedFill665 or type(terms) is not VenueTerms661:
        raise ValueError("MST_667_TYPED_FILL_TERMS")
    if (fill.venue, fill.terms_revision) != (terms.venue, terms.revision):
        raise ValueError("MST_667_EXACT_RULE_REVISION")
    if not terms.known_utc <= fill.event_utc or not terms.effective_from <= fill.event_utc < terms.effective_until:
        raise ValueError("MST_667_DATED_KNOWN_TERMS")
    if not fill.event_utc <= fill.known_utc <= cutoff or not terms.price_valid(fill.price):
        raise ValueError("MST_667_CAUSAL_PRICE")
    if type(fill.shares) is not int or fill.shares <= 0 or fill.shares % terms.lot:
        raise ValueError("MST_667_WHOLE_LOT")
    if type(fill.action) is not VNAction:
        raise ValueError("MST_667_EXPLICIT_SIDE")
    gross = Fraction(fill.price) * fill.shares
    buy = fill.action is VNAction.BUY
    commission = gross * Fraction(terms.buy_fee if buy else terms.sell_fee)
    tax = Fraction(0) if buy else gross * Fraction(terms.sell_tax)
    slip = Fraction(terms.slippage_per_share) * fill.shares
    delta = -gross - commission - slip if buy else gross - commission - tax - slip
    return FillCash667(gross, commission, tax, slip, delta)

@dataclass(frozen=True)
class SettlementLot668:
    acquisition: SimulatedFill665
    release_session: int
    release_known_utc: datetime
    consumed_shares: int
    snapshot_utc: datetime

    def __post_init__(self) -> None:
        require_utc(self.release_known_utc)
        require_utc(self.snapshot_utc)
        f = self.acquisition
        if type(f) is not SimulatedFill665 or f.action is not VNAction.BUY:
            raise ValueError("MST_668_EXACT_LONG_ACQUISITION")
        if type(f.shares) is not int or f.shares <= 0 or type(f.session_index) is not int or f.session_index < 0:
            raise ValueError("MST_668_ACQUISITION_QUANTITY_SESSION")
        if not f.event_utc <= f.known_utc <= self.snapshot_utc:
            raise ValueError("MST_668_CAUSAL_ACQUISITION")
        if type(self.release_session) is not int or self.release_session < f.session_index:
            raise ValueError("MST_668_EXPLICIT_RELEASE_SESSION")
        if not f.known_utc <= self.release_known_utc <= self.snapshot_utc:
            raise ValueError("MST_668_CAUSAL_RELEASE_EVIDENCE")
        if type(self.consumed_shares) is not int or not 0 <= self.consumed_shares <= f.shares:
            raise ValueError("MST_668_NO_OVERSELL")


def settled_sell_capacity668(order: OrderIntent660, session: SessionWindow662,
                             lots: tuple[SettlementLot668, ...], cutoff: datetime) -> int:
    require_utc(cutoff)
    if order.action is not VNAction.EXIT_LONG_SELL or not order.submitted_utc <= cutoff < order.expires_utc:
        raise ValueError("MST_668_CAUSAL_SELL_INTENT")
    if not session.permits(order.venue, cutoff, cutoff):
        raise ValueError("MST_668_EXPLICIT_MATCHING_SESSION")
    if type(lots) is not tuple or len(lots) > 4096 or any(type(x) is not SettlementLot668 for x in lots):
        raise ValueError("MST_668_BOUNDED_TYPED_LOTS")
    if len({x.acquisition.observation_id for x in lots}) != len(lots):
        raise ValueError("MST_668_DUPLICATE_ACQUISITION")
    available = 0
    for lot in lots:
        f = lot.acquisition
        if (f.instrument_id, f.venue, f.strategy) != (order.instrument_id, order.venue, order.plan.strategy):
            raise ValueError("MST_668_EXACT_HOLDING_SCOPE")
        if lot.snapshot_utc != cutoff:
            raise ValueError("MST_668_EXACT_HOLDING_SNAPSHOT")
        if lot.release_session > session.session_index:
            if lot.consumed_shares:
                raise ValueError("MST_668_CONSUMED_UNRELEASED_LOT")
            continue
        available += f.shares - lot.consumed_shares
    return min(order.shares, available)


def simulate_settled_sell668(order: OrderIntent660, terms: VenueTerms661, session: SessionWindow662,
                             lots: tuple[SettlementLot668, ...], quotes: tuple[Liquidity663, ...],
                             cutoff: datetime, *, remaining: int,
                             complete_inventory: bool) -> SimulatedFill665 | None:
    if type(remaining) is not int or not 0 <= remaining <= order.shares or remaining % terms.lot:
        raise ValueError("MST_668_EXACT_REMAINING_LOTS")
    # Restrict matching to the exact inventory snapshot clock; an older quote
    # cannot retroactively consume newly released or revised holdings.
    capacity = settled_sell_capacity668(order, session, lots, cutoff)
    visible = tuple(q for q in quotes if q.event_utc == cutoff)
    return simulate_fill665(order, terms, session, visible, cutoff,
                            remaining=min(remaining, capacity // terms.lot * terms.lot),
                            complete_inventory=complete_inventory)
