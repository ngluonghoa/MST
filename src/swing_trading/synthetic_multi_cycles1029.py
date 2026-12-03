"""Synthetic constrained multi-book settled cycles; never account or trading authority."""
from dataclasses import dataclass, replace
from datetime import datetime
from fractions import Fraction

from .synthetic_multi_cash979 import MultiCash979, reconcile987
from .synthetic_multi_budget969 import metrics977
from .synthetic_execution659 import Lifecycle666
from .synthetic_shared_sessions889 import lifecycle896
from .synthetic_settled919 import orders926


@dataclass(frozen=True)
class Closed1029:
    plan: MultiCash979

    def __post_init__(self) -> None:
        final = reconcile987(self.plan)
        if final.shares or final.receivable or final.basis or metrics977(self.plan.buys).reserved:
            raise ValueError("MST_1029_FLAT_SETTLED_ONLY")
        states = tuple(r.state.state for b in self.plan.books for r in
                       (*lifecycle896(b.replay.plan.buys.budget.replay),*orders926(b.replay)))
        if any(s in (Lifecycle666.OPEN,Lifecycle666.PARTIAL) for s in states):
            raise ValueError("MST_1029_TERMINAL_ORDERS")
        if final.cash != final.equity:
            raise ValueError("MST_1029_EXACT_SETTLED_EQUITY")

    @property
    def settled_cash(self) -> Fraction:
        return reconcile987(self.plan).cash
