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
