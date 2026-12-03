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
