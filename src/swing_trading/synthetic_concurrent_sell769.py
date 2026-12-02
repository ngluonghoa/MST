"""§769–778 common synthetic liquidation replay; no trading authority."""
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_execution659 import Lifecycle666
from .synthetic_multisell739 import SellResult746
from .synthetic_portfolio_sales679 import (
    PortfolioLiquidation685, SaleRecord682, CashReceipt684, apply_sale686, settle_cash687,
)
from .synthetic_portfolio669 import _encode678


@dataclass(frozen=True)
class ConcurrentSellPlan769:
    initial: PortfolioLiquidation685
    cutoff: datetime
    results: tuple[SellResult746,...]

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.initial) is not PortfolioLiquidation685:
            raise ValueError("MST_769_EXACT_FROZEN_PORTFOLIO")
        self.initial.__post_init__()
        if self.cutoff < self.initial.as_of:
            raise ValueError("MST_769_CAUSAL_CUTOFF")
        if type(self.results) is not tuple or len(self.results)>256:
            raise ValueError("MST_769_BOUNDED_RESULTS")
        for r in self.results:
            _scope769(self,r)


def _scope769(plan: ConcurrentSellPlan769,result: SellResult746) -> None:
    if type(result) is not SellResult746:
        raise ValueError("MST_769_TYPED_RESULT")
    result.__post_init__()
    schedule = result.inventory.schedule
    if schedule.initial != plan.initial or schedule.cutoff != plan.cutoff:
        raise ValueError("MST_769_EXACT_SHARED_INITIAL_AND_CUTOFF")

