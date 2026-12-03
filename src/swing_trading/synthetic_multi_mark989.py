"""Synthetic multi-book mark-to-market and observed liquidation drawdown; no trade authority."""
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from .synthetic_multi_cash979 import MultiCash979, events981


def cutoffs989(plan: MultiCash979) -> tuple[datetime, ...]:
    rows = events981(plan)
    return tuple(sorted({plan.buys.plan.cutoff,plan.cutoff,*(r.event.at for r in rows),
        *(b.replay.plan.sells.orders.calendar.cutoff for b in plan.books)}))
