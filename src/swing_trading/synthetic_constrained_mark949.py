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
