"""§879–888 synthetic shared-liquidity matching; not exchange priority or trade authority."""
from dataclasses import asdict, dataclass, replace
from datetime import datetime

from .contracts import Strategy
from .replay import require_utc
from .vn_backtest_execution_fixture import VNAction
from .synthetic_execution659 import (
    OrderIntent660, Liquidity663, Terminal666, SimulatedFill665,
    OrderState666, _eligible664, _identifier, simulate_fill665, reconcile_order666,
)
from .synthetic_multisession729 import SessionEvidence729
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class Contender879:
    order: OrderIntent660
    tie_priority: int

    def __post_init__(self) -> None:
        if type(self.order) is not OrderIntent660:
            raise ValueError("MST_879_EXACT_ORDER")
        self.order.__post_init__()
        if type(self.tie_priority) is not int or not 0 <= self.tie_priority < 4096:
            raise ValueError("MST_879_EXPLICIT_FIXTURE_PRIORITY")

    @property
    def key(self) -> tuple[datetime, int]:
        return self.order.submitted_utc, self.tie_priority
