"""Synthetic constrained acquisition-to-liquidation valuation; no historical or trade authority."""
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from .synthetic_shared_budget899 import BudgetTrace906, metrics907


def buy_cutoffs959(trace: BudgetTrace906) -> tuple[datetime, ...]:
    metrics907(trace)
    budget = trace.budget
    start = budget.config.frozen_utc
    calendar = budget.replay.study.orders.calendar
    end = calendar.cutoff
    if not start <= end or any(not start <= s.at <= end for s in trace.states):
        raise ValueError("MST_959_EXACT_BUY_WINDOW")
    times = {start, end, *(s.at for s in trace.states)}
    times.update(p.cutoff for p in calendar.pools if start <= p.cutoff <= end)
    return tuple(sorted(times))

from .replay import require_utc


@dataclass(frozen=True)
class BuyBalance960:
    at: datetime
    cash: Fraction
    reserved: Fraction
    available: Fraction
    risk: Fraction
    acquired: int
    acquisition_cost: Fraction


def balance960(trace: BudgetTrace906, at: datetime) -> BuyBalance960:
    require_utc(at)
    times = buy_cutoffs959(trace)
    if not times[0] <= at <= times[-1]:
        raise ValueError("MST_960_OUTSIDE_BUY_WINDOW")
    state = next(s for s in reversed(trace.states) if s.at <= at)
    b = trace.budget
    cash = state.cash(b.config)
    reserved = state.reserved(b.risks)
    return BuyBalance960(at, cash, reserved, cash - reserved, state.risk(b.risks),
                         sum(x.acquired_shares for x in state.balances),
                         sum((x.spent for x in state.balances), Fraction(0)))

from .synthetic_shared_sale909 import lots909
from .synthetic_constrained_mark949 import Holding950


def buy_holdings961(trace: BudgetTrace906, at: datetime) -> tuple[Holding950, ...]:
    balance = balance960(trace, at)
    quantities: dict[tuple[str, str], int] = {}
    costs: dict[tuple[str, str], Fraction] = {}
    for lot in lots909(trace):
        f = lot.acquisition
        if f.known_utc > at:
            continue
        key = (f.instrument_id, f.venue)
        quantities[key] = quantities.get(key, 0) + f.shares
        costs[key] = costs.get(key, Fraction(0)) + lot.cost
    rows = tuple(Holding950(*k, quantities[k], costs[k]) for k in sorted(quantities))
    if (sum(r.shares for r in rows), sum((r.cost for r in rows), Fraction(0))) != (
            balance.acquired, balance.acquisition_cost):
        raise ValueError("MST_961_EXACT_ACQUIRED_INVENTORY")
    return rows

from .synthetic_constrained_mark949 import _exact_marks951
from .synthetic_portfolio_actions689 import Mark695


def buy_marks962(trace: BudgetTrace906, at: datetime, marks: tuple[Mark695, ...],
                 max_age_seconds: int) -> dict[tuple[str, str], Mark695]:
    return _exact_marks951(buy_holdings961(trace, at), at, marks, max_age_seconds)

@dataclass(frozen=True)
class BuyPoint963:
    balance: BuyBalance960
    marked_value: Fraction

    @property
    def equity(self) -> Fraction:
        return self.balance.cash + self.marked_value

    @property
    def unrealized_pnl(self) -> Fraction:
        return self.marked_value - self.balance.acquisition_cost


def buy_point963(trace: BudgetTrace906, at: datetime, marks: tuple[Mark695, ...],
                 max_age_seconds: int) -> BuyPoint963:
    mapping = buy_marks962(trace, at, marks, max_age_seconds)
    h = buy_holdings961(trace, at)
    units = Fraction(trace.budget.config.unit_multiplier)
    value = sum((x.shares * units * mapping[(x.instrument_id, x.venue)].price for x in h), Fraction(0))
    point = BuyPoint963(balance960(trace, at), value)
    if point.equity != trace.budget.config.initial_cash + point.unrealized_pnl:
        raise ValueError("MST_963_EXACT_ACQUISITION_EQUITY")
    return point
