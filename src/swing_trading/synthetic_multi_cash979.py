"""Synthetic multi-instrument constrained liquidation and cash; no trade authority."""
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from .synthetic_multi_budget969 import MultiTrace976, metrics977
from .synthetic_constrained_cash929 import CashEvidence930
from .synthetic_shared_budget899 import states906


@dataclass(frozen=True)
class MultiCash979:
    buys: MultiTrace976
    books: tuple[CashEvidence930, ...]
    cutoff: datetime

    def __post_init__(self) -> None:
        metrics977(self.buys)
        if type(self.books) is not tuple or len(self.books) != len(self.buys.plan.books):
            raise ValueError("MST_979_EXACT_BOOK_INVENTORY")
        for book, budget in zip(self.books, self.buys.plan.books):
            if type(book) is not CashEvidence930:
                raise ValueError("MST_979_EXACT_CASH_EVIDENCE")
            book.__post_init__()
            trace = book.replay.plan.buys
            if trace.budget != budget or trace.states != states906(budget) or book.cutoff != self.cutoff:
                raise ValueError("MST_979_EXACT_BUY_BINDING_CUTOFF")
