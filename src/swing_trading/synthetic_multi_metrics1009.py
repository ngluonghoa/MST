"""Synthetic multi-book after-cost outcomes; never historical or trade authority."""
from dataclasses import dataclass
from fractions import Fraction

from .synthetic_multi_cash979 import MultiCash979, validate980
from .synthetic_constrained_metrics939 import AllocationOutcome939, _inputs939
from .synthetic_shared_sale909 import Lot909


@dataclass(frozen=True)
class BookOutcomes1009:
    instrument: str
    venue: str
    lots: tuple[Lot909,...]
    allocations: tuple[AllocationOutcome939,...]


def outcomes1009(plan: MultiCash979) -> tuple[BookOutcomes1009,...]:
    validate980(plan)
    result = []
    for book in plan.books:
        pool = book.replay.plan.sells.orders.calendar.pools[0]
        lots,rows = _inputs939(book.replay)
        result.append(BookOutcomes1009(pool.instrument,pool.evidence.session.venue,lots,rows))
    return tuple(result)
