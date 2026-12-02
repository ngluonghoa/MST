"""§709–718 synthetic experiment evidence; no historical or trading authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from math import sqrt
from random import Random
from .replay import require_utc
from .synthetic_execution659 import OrderIntent660, SimulatedFill665, Terminal666, Lifecycle666, OrderState666, reconcile_order666, _identifier
from .synthetic_portfolio669 import _encode678
from .synthetic_portfolio_metrics699 import MetricScope699, closed_lots701, outcome_distribution702, outcome_quality703, holding_duration704, turnover705, nominal_wilson708, FillRates707
from .synthetic_portfolio_actions689 import EquityPoint697, drawdown_report698
from .vn_backtest_execution_fixture import VNAction


@dataclass(frozen=True)
class SubmissionInventory709:
    scope: MetricScope699
    revision: str
    orders: tuple[OrderIntent660, ...]
    complete_fixture_inventory: bool

    def __post_init__(self) -> None:
        if type(self.scope) is not MetricScope699 or not _identifier(self.revision):
            raise ValueError("MST_709_EXACT_SUBMISSION_SCOPE")
        if self.complete_fixture_inventory is not True:
            raise ValueError("MST_709_EXPLICIT_COMPLETE_FIXTURE_INVENTORY")
        if type(self.orders) is not tuple or len(self.orders) > 8192:
            raise ValueError("MST_709_BOUNDED_ORDERS")
        _validate_orders709(self)


def _validate_orders709(inventory: SubmissionInventory709) -> None:
    ids: set[str] = set()
    alerts: set[str] = set()
    config = inventory.scope.state.base.config
    for o in inventory.orders:
        if type(o) is not OrderIntent660:
            raise ValueError("MST_709_TYPED_ORDER")
        o.__post_init__()
        if o.order_id in ids or o.alert_id in alerts:
            raise ValueError("MST_709_DUPLICATE_ORDER_OR_ALERT")
        if o.plan.strategy is not config.strategy:
            raise ValueError("MST_709_EXACT_STRATEGY")
        if not config.frozen_utc <= o.submitted_utc <= inventory.scope.cutoff:
            raise ValueError("MST_709_CAUSAL_SUBMISSION")
        ids.add(o.order_id)
        alerts.add(o.alert_id)


@dataclass(frozen=True)
class OrderHistory710:
    order: OrderIntent660
    fills: tuple[SimulatedFill665, ...]
    terminal: Terminal666 | None
    cutoff: datetime

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.order) is not OrderIntent660:
            raise ValueError("MST_710_EXACT_HISTORY_ORDER")
        self.order.__post_init__()
        if self.terminal is not None:
            if type(self.terminal) is not Terminal666:
                raise ValueError("MST_710_TYPED_TERMINAL")
            self.terminal.__post_init__()
        reconcile_order666(self.order,self.fills,self.cutoff,terminal=self.terminal)

    @property
    def result(self) -> OrderState666:
        return reconcile_order666(self.order,self.fills,self.cutoff,terminal=self.terminal)


@dataclass(frozen=True)
class OrderBook711:
    submissions: SubmissionInventory709
    histories: tuple[OrderHistory710, ...]

    def __post_init__(self) -> None:
        if type(self.submissions) is not SubmissionInventory709:
            raise ValueError("MST_711_EXACT_SUBMISSIONS")
        self.submissions.__post_init__()
        if type(self.histories) is not tuple or len(self.histories) > 8192:
            raise ValueError("MST_711_BOUNDED_HISTORY")
        _history_inventory711(self)


def _history_inventory711(book: OrderBook711) -> None:
    expected = {o.order_id:o for o in book.submissions.orders}
    seen: set[str] = set()
    fills: set[str] = set()
    for h in book.histories:
        if type(h) is not OrderHistory710:
            raise ValueError("MST_711_TYPED_HISTORY")
        h.__post_init__()
        key = h.order.order_id
        if key in seen or expected.get(key) != h.order or h.cutoff != book.submissions.scope.cutoff:
            raise ValueError("MST_711_EXACT_ORDER_AND_CUTOFF")
        seen.add(key)
        for f in h.fills:
            if f.observation_id in fills:
                raise ValueError("MST_711_REUSED_FILL_OBSERVATION")
            fills.add(f.observation_id)
    if seen != set(expected):
        raise ValueError("MST_711_MISSING_ORDER_HISTORY")

