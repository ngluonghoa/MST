"""§739–748 synthetic multi-session liquidation evidence; never trade authority."""
from dataclasses import dataclass, asdict, replace
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_execution659 import OrderIntent660, Terminal666, Lifecycle666, OrderState666, Liquidity663, SettlementLot668, simulate_settled_sell668, reconcile_order666, _identifier
from .synthetic_multisession729 import SessionEvidence729, _schedule730, _candidates731
from .synthetic_portfolio_sales679 import PortfolioLiquidation685, ShareRelease679, SaleAllocation680, SaleProof681, SaleRecord682, apply_sale686
from .synthetic_portfolio669 import _encode678
from .vn_backtest_execution_fixture import VNAction


@dataclass(frozen=True)
class SellSchedule739:
    initial: PortfolioLiquidation685
    order: OrderIntent660
    cutoff: datetime
    calendar_revision: str
    sessions: tuple[SessionEvidence729, ...]
    complete_fixture_inventory: bool

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.initial) is not PortfolioLiquidation685 or type(self.order) is not OrderIntent660:
            raise ValueError("MST_739_EXACT_INITIAL_AND_ORDER")
        self.initial.__post_init__()
        self.order.__post_init__()
        _sell_order739(self)
        if not _identifier(self.calendar_revision) or self.complete_fixture_inventory is not True:
            raise ValueError("MST_739_DECLARED_CALENDAR_INVENTORY")
        if type(self.sessions) is not tuple or len(self.sessions) > 4096:
            raise ValueError("MST_739_BOUNDED_SESSIONS")
        _schedule730(self.order,self.cutoff,self.calendar_revision,self.sessions)


def _sell_order739(schedule: SellSchedule739) -> None:
    state,order = schedule.initial,schedule.order
    if order.action is not VNAction.EXIT_LONG_SELL or order.plan.strategy is not state.base.config.strategy:
        raise ValueError("MST_739_ISOLATED_SELL_SCOPE")
    if not state.as_of <= order.submitted_utc <= schedule.cutoff:
        raise ValueError("MST_739_CAUSAL_ORDER")
    if order.order_id in state.base.order_ids or order.alert_id in state.base.alert_ids:
        raise ValueError("MST_739_REUSED_BUY_ID")
    if any(order.order_id == s.proof.order.order_id or order.alert_id == s.proof.order.alert_id for s in state.sales):
        raise ValueError("MST_739_REUSED_SALE_ID")

