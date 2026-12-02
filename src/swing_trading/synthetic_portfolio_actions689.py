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


@dataclass(frozen=True)
class Holding690:
    lot_id: str
    instrument_id: str
    venue: str
    shares: int
    cost_basis: Fraction
    unit_multiplier: Fraction

    def __post_init__(self) -> None:
        if not all(_identifier(x) for x in (self.lot_id, self.instrument_id)):
            raise ValueError("MST_690_LOT_IDENTITY")
        if self.venue not in {"HOSE", "HNX", "UPCOM"} or type(self.shares) is not int or self.shares <= 0:
            raise ValueError("MST_690_LOT_SCOPE_QUANTITY")
        if type(self.cost_basis) is not Fraction or self.cost_basis < 0:
            raise ValueError("MST_690_EXACT_COST")
        if type(self.unit_multiplier) is not Fraction or self.unit_multiplier <= 0:
            raise ValueError("MST_690_EXACT_UNITS")


def remaining_holdings690(base: PortfolioLiquidation685) -> tuple[Holding690, ...]:
    if type(base) is not PortfolioLiquidation685:
        raise ValueError("MST_690_EXACT_LIQUIDATION")
    base.__post_init__()
    consumed: dict[str, int] = {}
    for sale in base.sales:
        for allocation in sale.allocations:
            key = allocation.acquisition_id
            consumed[key] = consumed.get(key, 0) + allocation.shares
    holdings = []
    for lot in base.base.lots:
        fill = lot.proof.fill
        left = fill.shares - consumed.get(fill.observation_id, 0)
        if left:
            holdings.append(Holding690(fill.observation_id, fill.instrument_id, fill.venue,
                                       left, lot.acquisition_cost * Fraction(left, fill.shares),
                                       Fraction(lot.risk.unit_multiplier)))
    return tuple(holdings)


def _matching691(holding: Holding690, action: Action689) -> bool:
    return (holding.instrument_id, holding.venue) == (action.instrument_id, action.venue)


def split_holding691(holding: Holding690, action: Action689) -> Holding690:
    if type(holding) is not Holding690 or type(action) is not Action689:
        raise ValueError("MST_691_TYPED_SPLIT")
    if action.split_ratio is None or not _matching691(holding, action):
        raise ValueError("MST_691_EXACT_SPLIT_SCOPE")
    shares = holding.shares * action.split_ratio
    if shares.denominator != 1 or shares <= 0:
        raise ValueError("MST_691_FRACTIONAL_SHARE_POLICY_UNSPECIFIED")
    return replace(holding, shares=shares.numerator)


@dataclass(frozen=True)
class Entitlement692:
    action: Action689
    holding: Holding690

    def __post_init__(self) -> None:
        if type(self.action) is not Action689 or type(self.holding) is not Holding690:
            raise ValueError("MST_692_EXACT_ENTITLEMENT")
        if self.action.cash_per_share is None or not _matching691(self.holding, self.action):
            raise ValueError("MST_692_CASH_ACTION_SCOPE")

    @property
    def amount(self) -> Fraction:
        rate = self.action.cash_per_share
        if rate is None:
            raise ValueError("MST_692_MISSING_CASH_RATE")
        return rate * self.holding.shares * self.holding.unit_multiplier


def _replay693(base: PortfolioLiquidation685, actions: tuple[Action689, ...]) -> tuple[tuple[Holding690, ...], tuple[Entitlement692, ...]]:
    holdings = remaining_holdings690(base)
    entitlements: list[Entitlement692] = []
    previous = base.as_of
    seen: set[str] = set()
    for action in actions:
        if type(action) is not Action689 or action.action_id in seen:
            raise ValueError("MST_693_DUPLICATE_OR_INVALID_ACTION")
        action.__post_init__()
        if action.effective_utc <= previous:
            raise ValueError("MST_693_RETROACTIVE_ACTION_UNSUPPORTED")
        matched = tuple(h for h in holdings if _matching691(h, action))
        if not matched:
            raise ValueError("MST_693_ACTION_WITHOUT_FROZEN_HOLDINGS")
        if action.split_ratio is not None:
            holdings = tuple(split_holding691(h, action) if h in matched else h for h in holdings)
        else:
            entitlements.extend(Entitlement692(action,h) for h in matched)
        previous = action.known_utc
        seen.add(action.action_id)
    return holdings, tuple(entitlements)


@dataclass(frozen=True)
class ActionState693:
    base: PortfolioLiquidation685
    actions: tuple[Action689, ...] = ()

    def __post_init__(self) -> None:
        if type(self.actions) is not tuple or len(self.actions) > 4096:
            raise ValueError("MST_693_BOUNDED_ACTION_HISTORY")
        _replay693(self.base, self.actions)

    @property
    def as_of(self) -> datetime:
        return self.actions[-1].known_utc if self.actions else self.base.as_of

    @property
    def holdings(self) -> tuple[Holding690, ...]:
        return _replay693(self.base, self.actions)[0]

    @property
    def entitlements(self) -> tuple[Entitlement692, ...]:
        return _replay693(self.base, self.actions)[1]


def apply_action693(state: ActionState693, action: Action689) -> ActionState693:
    return replace(state, actions=state.actions + (action,))


@dataclass(frozen=True)
class DividendReceipt694:
    entitlement: Entitlement692
    revision: str
    released_utc: datetime
    received_utc: datetime
    known_utc: datetime

    def __post_init__(self) -> None:
        for t in (self.released_utc, self.received_utc, self.known_utc):
            require_utc(t)
        if type(self.entitlement) is not Entitlement692 or not _identifier(self.revision):
            raise ValueError("MST_694_EXACT_RECEIPT")
        if not self.entitlement.action.known_utc <= self.released_utc <= self.received_utc <= self.known_utc:
            raise ValueError("MST_694_CAUSAL_DIVIDEND_RECEIPT")


def _receipt_key694(e: Entitlement692) -> tuple[str, str]:
    return e.action.action_id, e.holding.lot_id


@dataclass(frozen=True)
class DividendState694:
    actions: ActionState693
    receipts: tuple[DividendReceipt694, ...] = ()

    def __post_init__(self) -> None:
        if type(self.actions) is not ActionState693 or type(self.receipts) is not tuple or len(self.receipts) > 4096:
            raise ValueError("MST_694_TYPED_HISTORY")
        self.actions.__post_init__()
        expected = {_receipt_key694(e): e for e in self.actions.entitlements}
        seen: set[tuple[str, str]] = set()
        previous = self.actions.as_of
        for r in self.receipts:
            if type(r) is not DividendReceipt694:
                raise ValueError("MST_694_TYPED_RECEIPT")
            r.__post_init__()
            key = _receipt_key694(r.entitlement)
            if key in seen or expected.get(key) != r.entitlement or r.known_utc < previous:
                raise ValueError("MST_694_DUPLICATE_OR_UNMATCHED_RECEIPT")
            seen.add(key)
            previous = r.known_utc

    @property
    def as_of(self) -> datetime:
        return self.receipts[-1].known_utc if self.receipts else self.actions.as_of

    @property
    def settled(self) -> Fraction:
        return sum((r.entitlement.amount for r in self.receipts), Fraction(0))

    @property
    def pending(self) -> Fraction:
        return sum((e.amount for e in self.actions.entitlements), Fraction(0)) - self.settled


def settle_dividend694(state: DividendState694, receipt: DividendReceipt694) -> DividendState694:
    return replace(state, receipts=state.receipts + (receipt,))


@dataclass(frozen=True)
class Mark695:
    instrument_id: str
    venue: str
    revision: str
    price: Fraction
    event_utc: datetime
    known_utc: datetime
    raw_post_action: bool = True

    def __post_init__(self) -> None:
        require_utc(self.event_utc)
        require_utc(self.known_utc)
        if not all(_identifier(x) for x in (self.instrument_id, self.revision)):
            raise ValueError("MST_695_MARK_IDENTITY")
        if self.venue not in {"HOSE", "HNX", "UPCOM"} or self.event_utc > self.known_utc:
            raise ValueError("MST_695_MARK_SCOPE_CLOCK")
        if type(self.price) is not Fraction or self.price <= 0 or self.raw_post_action is not True:
            raise ValueError("MST_695_EXACT_RAW_MARK")

    def visible(self, cutoff: datetime, max_age_seconds: int) -> bool:
        require_utc(cutoff)
        if type(max_age_seconds) is not int or not 0 <= max_age_seconds <= 31622400:
            raise ValueError("MST_695_EXPLICIT_FRESHNESS")
        return self.known_utc <= cutoff and cutoff-self.event_utc <= timedelta(seconds=max_age_seconds)


def _mark_inventory696(state: ActionState693, marks: tuple[Mark695, ...], cutoff: datetime,
                       max_age_seconds: int) -> dict[tuple[str, str], Mark695]:
    require_utc(cutoff)
    if type(state) is not ActionState693 or cutoff < state.as_of:
        raise ValueError("MST_696_EXACT_STATE_CUTOFF")
    if type(max_age_seconds) is not int or not 0 <= max_age_seconds <= 31622400:
        raise ValueError("MST_696_EXPLICIT_FRESHNESS")
    if type(marks) is not tuple or len(marks) > 4096:
        raise ValueError("MST_696_BOUNDED_MARKS")
    result: dict[tuple[str, str], Mark695] = {}
    for m in marks:
        if type(m) is not Mark695:
            raise ValueError("MST_696_TYPED_MARK")
        m.__post_init__()
        key = m.instrument_id, m.venue
        if key in result or not m.visible(cutoff, max_age_seconds):
            raise ValueError("MST_696_DUPLICATE_OR_UNAVAILABLE_MARK")
        if any((a.instrument_id, a.venue) == key and a.effective_utc > m.event_utc for a in state.actions):
            raise ValueError("MST_696_PRE_ACTION_MARK")
        result[key] = m
    if set(result) != {(h.instrument_id, h.venue) for h in state.holdings}:
        raise ValueError("MST_696_INCOMPLETE_OR_ORPHAN_MARK")
    return result


def marked_value696(state: ActionState693, marks: tuple[Mark695, ...], cutoff: datetime,
                    max_age_seconds: int) -> Fraction:
    mapping = _mark_inventory696(state, marks, cutoff, max_age_seconds)
    return sum((h.shares * h.unit_multiplier * mapping[(h.instrument_id, h.venue)].price
                for h in state.holdings), Fraction(0))


@dataclass(frozen=True)
class EquityPoint697:
    state: DividendState694
    marks: tuple[Mark695, ...]
    cutoff: datetime
    max_age_seconds: int

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.state) is not DividendState694 or self.cutoff < self.state.as_of:
            raise ValueError("MST_697_EXACT_EQUITY_CLOCK")
        self.state.__post_init__()
        marked_value696(self.state.actions, self.marks, self.cutoff, self.max_age_seconds)

    @property
    def settled_cash(self) -> Fraction:
        base = self.state.actions.base
        return base.base.cash + base.settled_proceeds + self.state.settled

    @property
    def receivables(self) -> Fraction:
        return self.state.actions.base.pending_proceeds + self.state.pending

    @property
    def equity(self) -> Fraction:
        return self.settled_cash + self.receivables + marked_value696(
            self.state.actions, self.marks, self.cutoff, self.max_age_seconds)


def _advance698(previous: EquityPoint697, current: EquityPoint697) -> None:
    a, b = previous.state, current.state
    if current.cutoff <= previous.cutoff or a.actions.base != b.actions.base:
        raise ValueError("MST_698_EXACT_FROZEN_SCOPE_CHRONOLOGY")
    old, new = a.actions.actions, b.actions.actions
    if new[:len(old)] != old or b.receipts[:len(a.receipts)] != a.receipts:
        raise ValueError("MST_698_HISTORY_REWRITE")
    if any(x.known_utc <= previous.cutoff for x in new[len(old):]):
        raise ValueError("MST_698_RETROACTIVE_ACTION_KNOWLEDGE")
    if any(x.known_utc <= previous.cutoff for x in b.receipts[len(a.receipts):]):
        raise ValueError("MST_698_RETROACTIVE_RECEIPT_KNOWLEDGE")


@dataclass(frozen=True)
class DrawdownReport698:
    point_count: int
    initial_equity: Fraction
    final_equity: Fraction
    peak_equity: Fraction
    max_drawdown: Fraction
    digest: str
    decision: str = "NO_TRADE"
    validated_backtest: bool = False


def drawdown_report698(points: tuple[EquityPoint697, ...]) -> DrawdownReport698:
    if type(points) is not tuple or not 1 <= len(points) <= 4096:
        raise ValueError("MST_698_BOUNDED_EQUITY_CURVE")
    if any(type(p) is not EquityPoint697 for p in points):
        raise ValueError("MST_698_TYPED_EQUITY_POINTS")
    for p in points:
        p.__post_init__()
    for a, b in zip(points, points[1:]):
        _advance698(a,b)
    values = tuple(p.equity for p in points)
    if values[0] <= 0 or any(v < 0 for v in values):
        raise ValueError("MST_698_POSITIVE_INITIAL_NONNEGATIVE_EQUITY")
    peak, maximum = values[0], Fraction(0)
    for value in values:
        peak = max(peak,value)
        maximum = max(maximum,(peak-value)/peak)
    encoded = json.dumps([asdict(p) for p in points], default=_encode678,
                         sort_keys=True,separators=(",",":"),ensure_ascii=True)
    return DrawdownReport698(len(points),values[0],values[-1],peak,maximum,
                             sha256(encoded.encode("utf-8")).hexdigest())
