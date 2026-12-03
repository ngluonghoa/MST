"""Synthetic multi-instrument shared buy budgets; no account or trade authority."""
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from .synthetic_shared_budget899 import Budget899
from .synthetic_portfolio669 import PortfolioConfig671


def _book_key969(book: Budget899) -> tuple[str, str]:
    pool = book.replay.study.orders.calendar.pools[0]
    return pool.instrument, pool.evidence.session.venue


@dataclass(frozen=True)
class MultiBudget969:
    config: PortfolioConfig671
    cutoff: datetime
    books: tuple[Budget899, ...]

    def __post_init__(self) -> None:
        if type(self.config) is not PortfolioConfig671:
            raise ValueError("MST_969_EXACT_CONFIG")
        self.config.__post_init__()
        if type(self.books) is not tuple or not 1 <= len(self.books) <= 64:
            raise ValueError("MST_969_BOUNDED_BOOKS")
        for book in self.books:
            if type(book) is not Budget899:
                raise ValueError("MST_969_EXACT_BOOK")
            book.__post_init__()
            if book.config != self.config or book.replay.study.orders.calendar.cutoff != self.cutoff:
                raise ValueError("MST_969_SHARED_CONFIG_CUTOFF")
        keys = tuple(_book_key969(b) for b in self.books)
        if keys != tuple(sorted(set(keys))):
            raise ValueError("MST_969_UNIQUE_CANONICAL_INSTRUMENTS")

def validate_ids970(plan: MultiBudget969) -> None:
    if type(plan) is not MultiBudget969:
        raise ValueError("MST_970_EXACT_PLAN")
    plan.__post_init__()
    orders = tuple(r.order.order_id for b in plan.books for r in b.risks)
    alerts = tuple(r.order.alert_id for b in plan.books for r in b.risks)
    quotes = tuple(q.observation_id for b in plan.books
                   for p in b.replay.study.orders.calendar.pools for q in p.evidence.observations)
    if any(len(x) != len(set(x)) for x in (orders, alerts, quotes)):
        raise ValueError("MST_970_REUSED_GLOBAL_ID")

from .synthetic_shared_budget899 import Event901, Kind901, events901


@dataclass(frozen=True)
class MultiEvent971:
    book: int
    ordinal: int
    event: Event901


def events971(plan: MultiBudget969) -> tuple[MultiEvent971, ...]:
    validate_ids970(plan)
    rows = tuple(MultiEvent971(i, j, e) for i, b in enumerate(plan.books)
                 for j, e in enumerate(events901(b)))
    if len(rows) > 8192:
        raise ValueError("MST_971_BOUNDED_EVENTS")
    rank = {Kind901.RESERVE: 0, Kind901.RELEASE: 1, Kind901.FILL: 2}
    return tuple(sorted(rows, key=lambda x: (x.event.at, rank[x.event.kind], x.book, x.ordinal)))

from .synthetic_shared_budget899 import Balance902, states906


@dataclass(frozen=True)
class MultiState972:
    at: datetime
    applied: tuple[int, ...]
    balances: tuple[Balance902, ...]


def states972(plan: MultiBudget969) -> tuple[MultiState972, ...]:
    events = events971(plan)
    local = tuple(states906(b) for b in plan.books)
    positions = [0] * len(local)
    rows = [MultiState972(plan.config.frozen_utc, tuple(positions),
                         tuple(b for states in local for b in states[0].balances))]
    for row in events:
        if row.ordinal != positions[row.book]:
            raise ValueError("MST_972_LOCAL_CAUSAL_PREFIX")
        positions[row.book] += 1
        rows.append(MultiState972(row.event.at, tuple(positions),
            tuple(b for i, states in enumerate(local) for b in states[positions[i]].balances)))
    return tuple(rows)

from .synthetic_portfolio669 import BuyRisk670


def _risks973(plan: MultiBudget969) -> tuple[BuyRisk670, ...]:
    return tuple(r for b in plan.books for r in b.risks)


def _cash973(plan: MultiBudget969, row: MultiState972) -> tuple[Fraction, Fraction]:
    cash = plan.config.initial_cash - sum((b.spent for b in row.balances), Fraction(0))
    reserved = sum((r.cash_per_share * b.reserved_shares
                    for r, b in zip(_risks973(plan), row.balances)), Fraction(0))
    if cash < reserved:
        raise ValueError("MST_973_SHARED_CASH_LIMIT")
    return cash, reserved


def cash_path973(plan: MultiBudget969) -> tuple[tuple[Fraction, Fraction], ...]:
    return tuple(_cash973(plan, row) for row in states972(plan))

def _risk974(plan: MultiBudget969, row: MultiState972) -> Fraction:
    risk = sum((r.risk_per_share * (b.reserved_shares + b.acquired_shares)
                for r, b in zip(_risks973(plan), row.balances)), Fraction(0))
    if risk > plan.config.risk_limit:
        raise ValueError("MST_974_SHARED_RISK_LIMIT")
    return risk


def risk_path974(plan: MultiBudget969) -> tuple[Fraction, ...]:
    return tuple(_risk974(plan, row) for row in states972(plan))

def _active975(plan: MultiBudget969, row: MultiState972) -> tuple[tuple[str, str], ...]:
    keys = {(r.order.instrument_id, r.order.venue)
            for r, b in zip(_risks973(plan), row.balances)
            if b.reserved_shares or b.acquired_shares}
    if len(keys) > plan.config.max_instruments:
        raise ValueError("MST_975_SHARED_INSTRUMENT_LIMIT")
    return tuple(sorted(keys))


def active_path975(plan: MultiBudget969) -> tuple[tuple[tuple[str, str], ...], ...]:
    return tuple(_active975(plan, row) for row in states972(plan))

def _limits976(plan: MultiBudget969, row: MultiState972) -> None:
    _cash973(plan, row)
    _risk974(plan, row)
    _active975(plan, row)


@dataclass(frozen=True)
class MultiTrace976:
    plan: MultiBudget969
    states: tuple[MultiState972, ...]

    def __post_init__(self) -> None:
        if type(self.states) is not tuple or self.states != states972(self.plan):
            raise ValueError("MST_976_EXACT_TRACE")
        for row in self.states:
            _limits976(self.plan, row)


def trace976(plan: MultiBudget969) -> MultiTrace976:
    return MultiTrace976(plan, states972(plan))

from .synthetic_shared_budget899 import BudgetTrace906, metrics907


@dataclass(frozen=True)
class MultiMetrics977:
    cash: Fraction
    reserved: Fraction
    available: Fraction
    risk: Fraction
    peak_reserved: Fraction
    peak_risk: Fraction
    minimum_available: Fraction
    peak_active: int
    acquired: int


def metrics977(trace: MultiTrace976) -> MultiMetrics977:
    if type(trace) is not MultiTrace976:
        raise ValueError("MST_977_EXACT_TRACE")
    trace.__post_init__()
    plan = trace.plan
    local = tuple(metrics907(BudgetTrace906(b, states906(b))) for b in plan.books)
    cash = tuple(_cash973(plan, row) for row in trace.states)
    risk = tuple(_risk974(plan, row) for row in trace.states)
    active = tuple(len(_active975(plan, row)) for row in trace.states)
    c, r = cash[-1]
    spent = sum((plan.config.initial_cash - m.cash for m in local), Fraction(0))
    acquired = sum(b.acquired_shares for b in trace.states[-1].balances)
    if (c, r, risk[-1], acquired) != (plan.config.initial_cash - spent,
            sum(m.reserved for m in local), sum(m.risk for m in local), sum(m.acquired for m in local)):
        raise ValueError("MST_977_FINAL_LIFECYCLE_CONSERVATION")
    return MultiMetrics977(c, r, c - r, risk[-1], max(x[1] for x in cash), max(risk),
                           min(a - b for a, b in cash), max(active), acquired)

from dataclasses import asdict
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class MultiReport978:
    digest: str
    metrics: MultiMetrics977
    scope: str = "SYNTHETIC_MULTI_INSTRUMENT_SHARED_BUY_BUDGET"
    decision: str = "NO_TRADE"
    real_account_verified: bool = False
    actual_exchange_priority_verified: bool = False
    settlement_verified: bool = False


def report978(trace: MultiTrace976) -> MultiReport978:
    metrics = metrics977(trace)
    return MultiReport978(_digest849(asdict(trace)), metrics)
