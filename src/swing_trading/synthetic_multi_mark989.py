"""Synthetic multi-book mark-to-market and observed liquidation drawdown; no trade authority."""
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from .synthetic_multi_cash979 import MultiCash979, events981


def cutoffs989(plan: MultiCash979) -> tuple[datetime, ...]:
    rows = events981(plan)
    return tuple(sorted({plan.buys.plan.cutoff,plan.cutoff,*(r.event.at for r in rows),
        *(b.replay.plan.sells.orders.calendar.cutoff for b in plan.books)}))

from .synthetic_constrained_mark949 import Holding950, inventory950
from .synthetic_multi_cash979 import validate980, _asof983


def inventory990(plan: MultiCash979, at: datetime) -> tuple[Holding950, ...]:
    validate980(plan)
    _asof983(plan,at)
    rows = tuple(h for book in plan.books for h in inventory950(book,at))
    keys = tuple((h.instrument_id,h.venue) for h in rows)
    if keys != tuple(sorted(set(keys))):
        raise ValueError("MST_990_UNIQUE_BOOK_INVENTORY")
    return rows

from .synthetic_constrained_mark949 import _exact_marks951
from .synthetic_portfolio_actions689 import Mark695


def marks991(plan: MultiCash979, at: datetime, marks: tuple[Mark695, ...],
             max_age_seconds: int) -> dict[tuple[str,str],Mark695]:
    return _exact_marks951(inventory990(plan,at),at,marks,max_age_seconds)

def value992(plan: MultiCash979, at: datetime, marks: tuple[Mark695, ...],
             max_age_seconds: int) -> Fraction:
    rows = inventory990(plan,at)
    mapping = _exact_marks951(rows,at,marks,max_age_seconds)
    units = Fraction(plan.buys.plan.config.unit_multiplier)
    return sum((h.shares*units*mapping[(h.instrument_id,h.venue)].price for h in rows),Fraction(0))

from .synthetic_multi_cash979 import equity985
from .synthetic_constrained_mark949 import Equity953


def snapshot993(plan: MultiCash979, at: datetime, marks: tuple[Mark695, ...],
                max_age_seconds: int) -> Equity953:
    cost = equity985(plan,at)
    rows = inventory990(plan,at)
    if (sum(h.shares for h in rows),sum(h.cost for h in rows)) != (cost.shares,cost.basis):
        raise ValueError("MST_993_EXACT_RESIDUAL_RECONCILIATION")
    value = value992(plan,at,marks,max_age_seconds)
    result = Equity953(at,cost.cash,cost.receivable,cost.basis,value,cost.realized_pnl)
    if result.equity != plan.buys.plan.config.initial_cash + result.realized_pnl + result.unrealized_pnl:
        raise ValueError("MST_993_SHARED_MARKED_EQUITY")
    return result

from .synthetic_constrained_mark949 import Sample954
from .replay import require_utc


def _samples994(plan: MultiCash979, samples: tuple[Sample954,...]) -> None:
    required = cutoffs989(plan)
    if type(samples) is not tuple or not 1 <= len(samples) <= 4096:
        raise ValueError("MST_994_BOUNDED_SAMPLES")
    for sample in samples:
        if type(sample) is not Sample954:
            raise ValueError("MST_994_EXACT_SAMPLE")
        require_utc(sample.at)
    times = tuple(s.at for s in samples)
    if times != tuple(sorted(set(times))):
        raise ValueError("MST_994_STRICT_CLOCK")
    if times[0] != required[0] or times[-1] != required[-1] or not set(required) <= set(times):
        raise ValueError("MST_994_COMPLETE_CUTOFFS")


def curve994(plan: MultiCash979, samples: tuple[Sample954,...],
             max_age_seconds: int) -> tuple[Equity953,...]:
    _samples994(plan,samples)
    rows = tuple(snapshot993(plan,s.at,s.marks,max_age_seconds) for s in samples)
    _revision_inventory955(samples)
    return rows

from .synthetic_constrained_mark949 import _revision_inventory955


def revisions995(plan: MultiCash979, samples: tuple[Sample954,...],
                 max_age_seconds: int) -> tuple[Mark695,...]:
    curve994(plan,samples,max_age_seconds)
    return _revision_inventory955(samples)

from .synthetic_constrained_mark949 import Drawdown956, _drawdown956


def drawdown996(plan: MultiCash979, samples: tuple[Sample954,...],
                 max_age_seconds: int) -> Drawdown956:
    return _drawdown956(curve994(plan,samples,max_age_seconds))

from .synthetic_constrained_mark949 import MarkMetrics957, _metrics957


def metrics997(plan: MultiCash979, samples: tuple[Sample954,...],
               max_age_seconds: int) -> MarkMetrics957:
    return _metrics957(curve994(plan,samples,max_age_seconds),plan.buys.plan.config.initial_cash)

from dataclasses import asdict
from .synthetic_manifest849 import _digest849
from .synthetic_multi_cash979 import MultiCashReport988, report988


@dataclass(frozen=True)
class MultiMarkReport998:
    digest: str
    cash_report: MultiCashReport988
    rows: tuple[Equity953,...]
    drawdown: Drawdown956
    metrics: MarkMetrics957
    revisions: tuple[Mark695,...]
    scope: str = "SYNTHETIC_MULTI_BOOK_POST_BUY_OBSERVED_MARKS_ONLY"
    decision: str = "NO_TRADE"
    historical_performance_verified: bool = False
    market_drawdown_verified: bool = False


def report998(plan: MultiCash979, samples: tuple[Sample954,...],
              max_age_seconds: int) -> MultiMarkReport998:
    rows = curve994(plan,samples,max_age_seconds)
    cash = report988(plan)
    last, cost = rows[-1],cash.final
    if (last.cash,last.receivable,last.residual_cost,last.realized_pnl) != (
            cost.cash,cost.receivable,cost.basis,cost.realized_pnl):
        raise ValueError("MST_998_EXACT_FINAL_CASH")
    digest = _digest849({"plan":asdict(plan),"samples":tuple(asdict(s) for s in samples),
                         "max_age_seconds":max_age_seconds})
    return MultiMarkReport998(digest,cash,rows,_drawdown956(rows),
        _metrics957(rows,plan.buys.plan.config.initial_cash),_revision_inventory955(samples))
