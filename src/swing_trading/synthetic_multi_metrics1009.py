"""Synthetic multi-book after-cost outcomes; never historical or trade authority."""
from dataclasses import dataclass
from fractions import Fraction

from .synthetic_multi_cash979 import MultiCash979, validate980
from .synthetic_constrained_metrics939 import AllocationOutcome939, _inputs939
from .synthetic_shared_sale909 import Lot909


@dataclass(frozen=True)
class BookOutcomes1009:
    instrument: str
    venue: str
    lots: tuple[Lot909,...]
    allocations: tuple[AllocationOutcome939,...]


def outcomes1009(plan: MultiCash979) -> tuple[BookOutcomes1009,...]:
    validate980(plan)
    result = []
    for book in plan.books:
        pool = book.replay.plan.sells.orders.calendar.pools[0]
        lots,rows = _inputs939(book.replay)
        result.append(BookOutcomes1009(pool.instrument,pool.evidence.session.venue,lots,rows))
    return tuple(result)

from .synthetic_multi_cash979 import reconcile987


@dataclass(frozen=True)
class Realized1010:
    shares: int
    acquisition_cost: Fraction
    proceeds: Fraction
    net_pnl: Fraction


def realized1010(plan: MultiCash979) -> Realized1010:
    rows = tuple(a for b in outcomes1009(plan) for a in b.allocations)
    equity = reconcile987(plan)
    cost = sum((a.cost for a in rows),Fraction(0))
    proceeds = sum((a.proceeds for a in rows),Fraction(0))
    shares = sum(a.shares for a in rows)
    if (proceeds-cost != equity.realized_pnl or
            shares+equity.shares != sum(b.acquired_shares for b in plan.buys.states[-1].balances)):
        raise ValueError("MST_1010_EXACT_REALIZED_RECONCILIATION")
    return Realized1010(shares,cost,proceeds,proceeds-cost)

from .synthetic_constrained_metrics939 import ClosedLot940, _closed940


def closed1011(plan: MultiCash979) -> tuple[ClosedLot940,...]:
    return tuple(lot for b in outcomes1009(plan) for lot in _closed940(b.lots,b.allocations))

from .synthetic_portfolio_metrics699 import OutcomeDistribution702
from .synthetic_constrained_metrics939 import _distribution941


def distribution1012(plan: MultiCash979) -> OutcomeDistribution702:
    return _distribution941(closed1011(plan))

from .synthetic_portfolio_metrics699 import OutcomeQuality703
from .synthetic_constrained_metrics939 import _quality942


def quality1013(plan: MultiCash979) -> OutcomeQuality703:
    return _quality942(closed1011(plan))

from .synthetic_portfolio_metrics699 import HoldingDuration704
from .synthetic_constrained_metrics939 import _holding943


def holding1014(plan: MultiCash979) -> HoldingDuration704:
    books = outcomes1009(plan)
    return _holding943(tuple(l for b in books for l in b.lots),
                       tuple(a for b in books for a in b.allocations))

from .synthetic_portfolio_metrics699 import Turnover705
from .synthetic_constrained_metrics939 import turnover944


def turnover1015(plan: MultiCash979) -> Turnover705:
    validate980(plan)
    rows = tuple(turnover944(b.replay) for b in plan.books)
    buy = sum((r.gross_buy_notional for r in rows),Fraction(0))
    sell = sum((r.gross_sell_notional for r in rows),Fraction(0))
    capital = plan.buys.plan.config.initial_cash
    return Turnover705(buy,sell,capital,(buy+sell)/capital)

from .synthetic_constrained_metrics939 import OrderMetrics946, _rates945, _sell_quantities945
from .synthetic_shared_sessions889 import lifecycle896


def rates1016(plan: MultiCash979) -> OrderMetrics946:
    validate980(plan)
    buys = tuple((r.state.filled,r.state.remaining) for b in plan.books
                 for r in lifecycle896(b.replay.plan.buys.budget.replay))
    sells = tuple(q for b in plan.books for q in _sell_quantities945(b.replay))
    return OrderMetrics946(_rates945(buys),_rates945(sells),_rates945(buys+sells))

from .synthetic_constrained_metrics939 import Nominal947, _nominal947


def uncertainty1017(plan: MultiCash979, *, assume_iid: bool) -> Nominal947:
    return _nominal947(distribution1012(plan),rates1016(plan),assume_iid=assume_iid)
