"""Synthetic multi-book mark-to-market and observed liquidation drawdown; no trade authority."""
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from .synthetic_multi_cash979 import MultiCash979, events981


def cutoffs989(plan: MultiCash979) -> tuple[datetime, ...]:
    rows = events981(plan)
    return tuple(sorted({plan.buys.plan.cutoff,plan.cutoff,*(r.event.at for r in rows),
        *(b.replay.plan.sells.orders.calendar.cutoff for b in plan.books)}))

from .synthetic_constrained_mark949 import Holding950, inventory950
from .synthetic_multi_cash979 import validate980, _asof983


def inventory990(plan: MultiCash979, at: datetime) -> tuple[Holding950, ...]:
    validate980(plan)
    _asof983(plan,at)
    rows = tuple(h for book in plan.books for h in inventory950(book,at))
    keys = tuple((h.instrument_id,h.venue) for h in rows)
    if keys != tuple(sorted(set(keys))):
        raise ValueError("MST_990_UNIQUE_BOOK_INVENTORY")
    return rows

from .synthetic_constrained_mark949 import _exact_marks951
from .synthetic_portfolio_actions689 import Mark695


def marks991(plan: MultiCash979, at: datetime, marks: tuple[Mark695, ...],
             max_age_seconds: int) -> dict[tuple[str,str],Mark695]:
    return _exact_marks951(inventory990(plan,at),at,marks,max_age_seconds)

def value992(plan: MultiCash979, at: datetime, marks: tuple[Mark695, ...],
             max_age_seconds: int) -> Fraction:
    rows = inventory990(plan,at)
    mapping = _exact_marks951(rows,at,marks,max_age_seconds)
    units = Fraction(plan.buys.plan.config.unit_multiplier)
    return sum((h.shares*units*mapping[(h.instrument_id,h.venue)].price for h in rows),Fraction(0))

from .synthetic_multi_cash979 import equity985
from .synthetic_constrained_mark949 import Equity953


def snapshot993(plan: MultiCash979, at: datetime, marks: tuple[Mark695, ...],
                max_age_seconds: int) -> Equity953:
    cost = equity985(plan,at)
    rows = inventory990(plan,at)
    if (sum(h.shares for h in rows),sum(h.cost for h in rows)) != (cost.shares,cost.basis):
        raise ValueError("MST_993_EXACT_RESIDUAL_RECONCILIATION")
    value = value992(plan,at,marks,max_age_seconds)
    result = Equity953(at,cost.cash,cost.receivable,cost.basis,value,cost.realized_pnl)
    if result.equity != plan.buys.plan.config.initial_cash + result.realized_pnl + result.unrealized_pnl:
        raise ValueError("MST_993_SHARED_MARKED_EQUITY")
    return result
