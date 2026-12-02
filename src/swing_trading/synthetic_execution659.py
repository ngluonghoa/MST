"""§659–668 offline synthetic execution contracts; never broker or trade authority."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum

from .contracts import Strategy
from .replay import require_utc
from .vn_backtest_execution_fixture import VNAction


def _positive(value: Decimal) -> bool:
    return type(value) is Decimal and value.is_finite() and value > 0


def _nonnegative(value: Decimal) -> bool:
    return _positive(value) or (type(value) is Decimal and value.is_finite() and value == 0)


def _identifier(value: str) -> bool:
    return type(value) is str and 0 < len(value.strip()) <= 128


@dataclass(frozen=True)
class SimulationPlan659:
    strategy: Strategy
    revision: str
    frozen_utc: datetime
    holding_sessions: int
    max_risk_cash: Decimal
    synthetic_only: bool = True

    def __post_init__(self) -> None:
        require_utc(self.frozen_utc)
        if type(self.strategy) is not Strategy or not _identifier(self.revision):
            raise ValueError("MST_659_PLAN_ID")
        if type(self.holding_sessions) is not int:
            raise ValueError("MST_659_HORIZON_TYPE")
        lower, upper = (3, 10) if self.strategy is Strategy.SHORT else (10, 60)
        if not lower <= self.holding_sessions <= upper or not _positive(self.max_risk_cash):
            raise ValueError("MST_659_EXPLICIT_STRATEGY_POLICY")
        if self.synthetic_only is not True:
            raise ValueError("MST_659_SYNTHETIC_ONLY")

    @property
    def action_eligible(self) -> bool:
        return False

@dataclass(frozen=True)
class OrderIntent660:
    plan: SimulationPlan659
    instrument_id: str
    venue: str
    alert_id: str
    order_id: str
    action: VNAction
    alert_utc: datetime
    submitted_utc: datetime
    expires_utc: datetime
    shares: int
    limit: Decimal

    def __post_init__(self) -> None:
        for t in (self.alert_utc, self.submitted_utc, self.expires_utc):
            require_utc(t)
        if type(self.plan) is not SimulationPlan659 or type(self.action) is not VNAction:
            raise ValueError("MST_660_EXACT_PLAN_AND_ACTION")
        if not all(_identifier(x) for x in (self.instrument_id, self.alert_id, self.order_id)):
            raise ValueError("MST_660_EXPLICIT_IDS")
        if self.venue not in ("HOSE", "HNX", "UPCOM"):
            raise ValueError("MST_660_EXPLICIT_VENUE")
        if not self.plan.frozen_utc <= self.alert_utc <= self.submitted_utc < self.expires_utc:
            raise ValueError("MST_660_CAUSAL_ORDER_CLOCK")
        if type(self.shares) is not int or self.shares <= 0 or not _positive(self.limit):
            raise ValueError("MST_660_EXPLICIT_SIZE_LIMIT")
