"""§789–798 synthetic closed concurrent cycles; no historical or trade authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .synthetic_concurrent_sell769 import ConcurrentRoundTrip777
from .synthetic_experiment709 import SubmissionInventory709
from .synthetic_portfolio_metrics699 import MetricScope699


def submissions789(trip: ConcurrentRoundTrip777) -> SubmissionInventory709:
    if type(trip) is not ConcurrentRoundTrip777:
        raise ValueError("MST_789_EXACT_ROUND_TRIP")
    trip.__post_init__()
    final = trip.sell.final
    scope = MetricScope699(final,"concurrent-cycle",final.as_of)
    orders = (tuple(b.risk.order for b in trip.buy.plan.buys)
              + tuple(r.inventory.schedule.order for r in trip.sell.evidence.plan.results))
    return SubmissionInventory709(scope,"concurrent-submissions",orders,True)

from .synthetic_execution659 import Lifecycle666, OrderState666
from .synthetic_experiment709 import OrderHistory710


def _terminal_history790(history: OrderHistory710, observed: OrderState666) -> OrderHistory710:
    if observed.state in (Lifecycle666.OPEN,Lifecycle666.PARTIAL) or history.result!=observed:
        raise ValueError("MST_790_NO_UNOBSERVED_TERMINAL_TRANSITION")
    return history


def histories790(trip: ConcurrentRoundTrip777) -> tuple[OrderHistory710,...]:
    submissions789(trip)
    cutoff = trip.sell.final.as_of
    buys = tuple(_terminal_history790(OrderHistory710(b.risk.order,tuple(s.fill for s in b.result.steps),
                 b.result.terminal,cutoff),b.result.state) for b in trip.buy.plan.buys)
    sells = tuple(_terminal_history790(OrderHistory710(r.inventory.schedule.order,
                  tuple(s.proof.fill for s in r.records),r.terminal,cutoff),r.order_state)
                  for r in trip.sell.evidence.plan.results)
    return buys+sells

from .synthetic_experiment709 import OrderBook711,ReconciledBook713,lifecycle_metrics714


def reconciled791(trip: ConcurrentRoundTrip777) -> ReconciledBook713:
    return ReconciledBook713(OrderBook711(submissions789(trip),histories790(trip)))
