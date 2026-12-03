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
