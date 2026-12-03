"""Synthetic multi-instrument shared buy budgets; no account or trade authority."""
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from .synthetic_shared_budget899 import Budget899
from .synthetic_portfolio669 import PortfolioConfig671


def _book_key969(book: Budget899) -> tuple[str, str]:
    pool = book.replay.study.orders.calendar.pools[0]
    return pool.instrument, pool.evidence.session.venue


@dataclass(frozen=True)
class MultiBudget969:
    config: PortfolioConfig671
    cutoff: datetime
    books: tuple[Budget899, ...]

    def __post_init__(self) -> None:
        if type(self.config) is not PortfolioConfig671:
            raise ValueError("MST_969_EXACT_CONFIG")
        self.config.__post_init__()
        if type(self.books) is not tuple or not 1 <= len(self.books) <= 64:
            raise ValueError("MST_969_BOUNDED_BOOKS")
        for book in self.books:
            if type(book) is not Budget899:
                raise ValueError("MST_969_EXACT_BOOK")
            book.__post_init__()
            if book.config != self.config or book.replay.study.orders.calendar.cutoff != self.cutoff:
                raise ValueError("MST_969_SHARED_CONFIG_CUTOFF")
        keys = tuple(_book_key969(b) for b in self.books)
        if keys != tuple(sorted(set(keys))):
            raise ValueError("MST_969_UNIQUE_CANONICAL_INSTRUMENTS")

def validate_ids970(plan: MultiBudget969) -> None:
    if type(plan) is not MultiBudget969:
        raise ValueError("MST_970_EXACT_PLAN")
    plan.__post_init__()
    orders = tuple(r.order.order_id for b in plan.books for r in b.risks)
    alerts = tuple(r.order.alert_id for b in plan.books for r in b.risks)
    quotes = tuple(q.observation_id for b in plan.books
                   for p in b.replay.study.orders.calendar.pools for q in p.evidence.observations)
    if any(len(x) != len(set(x)) for x in (orders, alerts, quotes)):
        raise ValueError("MST_970_REUSED_GLOBAL_ID")
