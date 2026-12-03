"""§899–908 synthetic shared-buy budget evidence; no live account or release authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from enum import Enum
from fractions import Fraction

from .synthetic_portfolio669 import PortfolioConfig671, BuyRisk670
from .synthetic_shared_sessions889 import Replay895, lifecycle896
from .synthetic_execution659 import SimulatedFill665, Lifecycle666, fill_cash667
from .synthetic_manifest849 import _digest849
from .vn_backtest_execution_fixture import VNAction


@dataclass(frozen=True)
class Budget899:
    replay: Replay895
    config: PortfolioConfig671
    risks: tuple[BuyRisk670,...]

    def __post_init__(self) -> None:
        if type(self.replay) is not Replay895 or type(self.config) is not PortfolioConfig671:
            raise ValueError("MST_899_EXACT_REPLAY_CONFIG")
        lifecycle896(self.replay)
        self.config.__post_init__()
        self._risks()

    def _risks(self) -> None:
        contenders = self.replay.study.orders.contenders
        if type(self.risks) is not tuple or len(self.risks)!=len(contenders):
            raise ValueError("MST_899_EXACT_RISK_INVENTORY")
        for c,r in zip(contenders,self.risks):
            if type(r) is not BuyRisk670 or r.order!=c.order:
                raise ValueError("MST_899_EXACT_ORDER_RISK")
            r.__post_init__()
            self._scope(r)

    def _scope(self,r: BuyRisk670) -> None:
        c,o = self.config,r.order
        if o.action is not VNAction.BUY or (o.plan.strategy,r.currency_policy,r.unit_multiplier)!=(
                c.strategy,c.currency_policy,c.unit_multiplier):
            raise ValueError("MST_899_EXACT_PORTFOLIO_SCOPE")
        if c.frozen_utc>o.plan.frozen_utc:
            raise ValueError("MST_899_CAUSAL_CONFIG")
