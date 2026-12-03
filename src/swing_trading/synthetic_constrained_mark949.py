"""Synthetic post-buy constrained equity; not historical performance or trade authority."""
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from .synthetic_constrained_cash929 import CashEvidence930, events931


def cutoffs949(evidence: CashEvidence930) -> tuple[datetime, ...]:
    events = events931(evidence)
    plan = evidence.replay.plan
    start = plan.buys.budget.replay.study.orders.calendar.cutoff
    end = plan.sells.orders.calendar.cutoff
    return tuple(sorted({start, end, evidence.cutoff, *(e.at for e in events)}))

from .synthetic_constrained_cash929 import residual934
from .synthetic_shared_sale909 import lots909


@dataclass(frozen=True)
class Holding950:
    instrument_id: str
    venue: str
    shares: int
    cost: Fraction


def inventory950(evidence: CashEvidence930, at: datetime) -> tuple[Holding950, ...]:
    lots = {lot.key: lot.acquisition for lot in lots909(evidence.replay.plan.buys)}
    quantities: dict[tuple[str, str], int] = {}
    costs: dict[tuple[str, str], Fraction] = {}
    for row in residual934(evidence, at):
        if row.remaining == 0:
            continue
        f = lots[row.key]
        key = (f.instrument_id, f.venue)
        quantities[key] = quantities.get(key, 0) + row.remaining
        costs[key] = costs.get(key, Fraction(0)) + row.residual_cost
    return tuple(Holding950(*k, quantities[k], costs[k]) for k in sorted(quantities))

from .synthetic_portfolio_actions689 import Mark695


def marks951(evidence: CashEvidence930, at: datetime, marks: tuple[Mark695, ...],
             max_age_seconds: int) -> dict[tuple[str, str], Mark695]:
    holdings = inventory950(evidence, at)
    if type(marks) is not tuple or len(marks) > 4096:
        raise ValueError("MST_951_BOUNDED_MARKS")
    if type(max_age_seconds) is not int or not 0 <= max_age_seconds <= 31622400:
        raise ValueError("MST_951_EXPLICIT_FRESHNESS")
    result: dict[tuple[str, str], Mark695] = {}
    for mark in marks:
        if type(mark) is not Mark695:
            raise ValueError("MST_951_TYPED_MARK")
        mark.__post_init__()
        key = (mark.instrument_id, mark.venue)
        if key in result or not mark.visible(at, max_age_seconds):
            raise ValueError("MST_951_DUPLICATE_OR_UNAVAILABLE_MARK")
        result[key] = mark
    if set(result) != {(h.instrument_id, h.venue) for h in holdings}:
        raise ValueError("MST_951_INCOMPLETE_OR_ORPHAN_MARK")
    return result

@dataclass(frozen=True)
class Valuation952:
    holding: Holding950
    mark: Mark695
    value: Fraction


def values952(evidence: CashEvidence930, at: datetime, marks: tuple[Mark695, ...],
              max_age_seconds: int) -> tuple[Valuation952, ...]:
    mapping = marks951(evidence, at, marks, max_age_seconds)
    units = Fraction(evidence.replay.plan.buys.budget.config.unit_multiplier)
    rows = []
    for h in inventory950(evidence, at):
        mark = mapping[(h.instrument_id, h.venue)]
        rows.append(Valuation952(h, mark, h.shares * units * mark.price))
    return tuple(rows)
