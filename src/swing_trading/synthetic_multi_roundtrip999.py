"""Synthetic shared-portfolio full observed equity; no historical or trading authority."""
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from .synthetic_multi_budget969 import MultiTrace976, metrics977


def cutoffs999(trace: MultiTrace976) -> tuple[datetime, ...]:
    metrics977(trace)
    plan = trace.plan
    start, end = plan.config.frozen_utc, plan.cutoff
    if start > end or any(not start <= s.at <= end for s in trace.states):
        raise ValueError("MST_999_EXACT_ACQUISITION_WINDOW")
    times = {start, end, *(s.at for s in trace.states)}
    times.update(p.cutoff for b in plan.books for p in b.replay.study.orders.calendar.pools
                 if start <= p.cutoff <= end)
    return tuple(sorted(times))
