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
