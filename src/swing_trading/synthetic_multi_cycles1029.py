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

from .synthetic_portfolio669 import PortfolioConfig671


def funding1030(previous: Closed1029, config: PortfolioConfig671) -> None:
    if type(previous) is not Closed1029 or type(config) is not PortfolioConfig671:
        raise ValueError("MST_1030_EXACT_FUNDING")
    previous.__post_init__()
    config.__post_init__()
    old = previous.plan.buys.plan.config
    if (config.account_id,config.strategy,config.currency_policy,config.unit_multiplier) != (
            old.account_id,old.strategy,old.currency_policy,old.unit_multiplier):
        raise ValueError("MST_1030_ACCOUNT_SCOPE")
    if config.frozen_utc < previous.plan.cutoff or config.initial_cash != previous.settled_cash:
        raise ValueError("MST_1030_CAUSAL_SETTLED_CAPITAL")


def next_config1030(previous: Closed1029, at: datetime, *, risk_limit: Fraction,
                    max_instruments: int) -> PortfolioConfig671:
    if type(previous) is not Closed1029:
        raise ValueError("MST_1030_EXACT_CYCLE")
    config = replace(previous.plan.buys.plan.config,frozen_utc=at,initial_cash=previous.settled_cash,
                     risk_limit=risk_limit,max_instruments=max_instruments)
    funding1030(previous,config)
    return config
