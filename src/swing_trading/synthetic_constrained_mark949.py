"""Synthetic post-buy constrained equity; not historical performance or trade authority."""
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from .synthetic_constrained_cash929 import CashEvidence930, events931


def cutoffs949(evidence: CashEvidence930) -> tuple[datetime, ...]:
    events = events931(evidence)
    plan = evidence.replay.plan
    start = plan.buys.budget.replay.study.orders.calendar.cutoff
    end = plan.sells.orders.calendar.cutoff
    return tuple(sorted({start, end, evidence.cutoff, *(e.at for e in events)}))

from .synthetic_constrained_cash929 import residual934
from .synthetic_shared_sale909 import lots909


@dataclass(frozen=True)
class Holding950:
    instrument_id: str
    venue: str
    shares: int
    cost: Fraction


def inventory950(evidence: CashEvidence930, at: datetime) -> tuple[Holding950, ...]:
    lots = {lot.key: lot.acquisition for lot in lots909(evidence.replay.plan.buys)}
    quantities: dict[tuple[str, str], int] = {}
    costs: dict[tuple[str, str], Fraction] = {}
    for row in residual934(evidence, at):
        if row.remaining == 0:
            continue
        f = lots[row.key]
        key = (f.instrument_id, f.venue)
        quantities[key] = quantities.get(key, 0) + row.remaining
        costs[key] = costs.get(key, Fraction(0)) + row.residual_cost
    return tuple(Holding950(*k, quantities[k], costs[k]) for k in sorted(quantities))

from .synthetic_portfolio_actions689 import Mark695


def marks951(evidence: CashEvidence930, at: datetime, marks: tuple[Mark695, ...],
             max_age_seconds: int) -> dict[tuple[str, str], Mark695]:
    return _exact_marks951(inventory950(evidence, at), at, marks, max_age_seconds)


def _exact_marks951(holdings: tuple[Holding950, ...], at: datetime, marks: tuple[Mark695, ...],
                    max_age_seconds: int) -> dict[tuple[str, str], Mark695]:
    if type(marks) is not tuple or len(marks) > 4096:
        raise ValueError("MST_951_BOUNDED_MARKS")
    if type(max_age_seconds) is not int or not 0 <= max_age_seconds <= 31622400:
        raise ValueError("MST_951_EXPLICIT_FRESHNESS")
    result: dict[tuple[str, str], Mark695] = {}
    for mark in marks:
        if type(mark) is not Mark695:
            raise ValueError("MST_951_TYPED_MARK")
        mark.__post_init__()
        key = (mark.instrument_id, mark.venue)
        if key in result or not mark.visible(at, max_age_seconds):
            raise ValueError("MST_951_DUPLICATE_OR_UNAVAILABLE_MARK")
        result[key] = mark
    if set(result) != {(h.instrument_id, h.venue) for h in holdings}:
        raise ValueError("MST_951_INCOMPLETE_OR_ORPHAN_MARK")
    return result

@dataclass(frozen=True)
class Valuation952:
    holding: Holding950
    mark: Mark695
    value: Fraction


def values952(evidence: CashEvidence930, at: datetime, marks: tuple[Mark695, ...],
              max_age_seconds: int) -> tuple[Valuation952, ...]:
    mapping = marks951(evidence, at, marks, max_age_seconds)
    units = Fraction(evidence.replay.plan.buys.budget.config.unit_multiplier)
    rows = []
    for h in inventory950(evidence, at):
        mark = mapping[(h.instrument_id, h.venue)]
        rows.append(Valuation952(h, mark, h.shares * units * mark.price))
    return tuple(rows)

from .synthetic_constrained_cash929 import equity935


@dataclass(frozen=True)
class Equity953:
    at: datetime
    cash: Fraction
    receivable: Fraction
    residual_cost: Fraction
    marked_value: Fraction
    realized_pnl: Fraction

    @property
    def equity(self) -> Fraction:
        return self.cash + self.receivable + self.marked_value

    @property
    def unrealized_pnl(self) -> Fraction:
        return self.marked_value - self.residual_cost


def snapshot953(evidence: CashEvidence930, at: datetime, marks: tuple[Mark695, ...],
                max_age_seconds: int) -> Equity953:
    rows = values952(evidence, at, marks, max_age_seconds)
    cost = equity935(evidence, at)
    if (sum(r.holding.shares for r in rows) != cost.remaining_shares
            or sum((r.holding.cost for r in rows), Fraction(0)) != cost.residual_cost):
        raise ValueError("MST_953_EXACT_RESIDUAL_RECONCILIATION")
    result = Equity953(at, cost.cash, cost.receivable, cost.residual_cost,
                       sum((r.value for r in rows), Fraction(0)), cost.realized_pnl)
    initial = evidence.replay.plan.buys.budget.config.initial_cash
    if result.equity != initial + result.realized_pnl + result.unrealized_pnl:
        raise ValueError("MST_953_EXACT_MARKED_EQUITY")
    return result

from .replay import require_utc


@dataclass(frozen=True)
class Sample954:
    at: datetime
    marks: tuple[Mark695, ...]


def curve954(evidence: CashEvidence930, samples: tuple[Sample954, ...],
             max_age_seconds: int) -> tuple[Equity953, ...]:
    required = cutoffs949(evidence)
    if type(samples) is not tuple or not 1 <= len(samples) <= 4096:
        raise ValueError("MST_954_BOUNDED_SAMPLES")
    for sample in samples:
        if type(sample) is not Sample954:
            raise ValueError("MST_954_TYPED_SAMPLE")
        require_utc(sample.at)
    times = tuple(s.at for s in samples)
    if times != tuple(sorted(set(times))):
        raise ValueError("MST_954_STRICT_SAMPLE_CHRONOLOGY")
    if times[0] != required[0] or times[-1] != required[-1] or not set(required) <= set(times):
        raise ValueError("MST_954_EXACT_TRANSITION_COVERAGE")
    rows = tuple(snapshot953(evidence, s.at, s.marks, max_age_seconds) for s in samples)
    _revision_inventory955(samples)
    return rows

def _revision_inventory955(samples: tuple[Sample954, ...]) -> tuple[Mark695, ...]:
    revisions: dict[tuple[str, str, str], Mark695] = {}
    for sample in samples:
        for mark in sample.marks:
            key = (mark.instrument_id, mark.venue, mark.revision)
            if revisions.setdefault(key, mark) != mark:
                raise ValueError("MST_955_MARK_REVISION_REWRITE")
    return tuple(revisions[k] for k in sorted(revisions))


def revisions955(evidence: CashEvidence930, samples: tuple[Sample954, ...],
                 max_age_seconds: int) -> tuple[Mark695, ...]:
    curve954(evidence, samples, max_age_seconds)
    return _revision_inventory955(samples)

@dataclass(frozen=True)
class Drawdown956:
    maximum: Fraction
    peak_at: datetime
    trough_at: datetime
    peak_equity: Fraction
    trough_equity: Fraction


def _drawdown956(rows: tuple[Equity953, ...]) -> Drawdown956:
    high = rows[0]
    if high.equity <= 0 or any(r.equity < 0 for r in rows):
        raise ValueError("MST_956_POSITIVE_INITIAL_NONNEGATIVE_PATH")
    worst_peak, worst_trough = high, high
    maximum = Fraction(0)
    for row in rows:
        if row.equity > high.equity:
            high = row
        loss = (high.equity - row.equity) / high.equity
        if loss > maximum:
            maximum, worst_peak, worst_trough = loss, high, row
    return Drawdown956(maximum, worst_peak.at, worst_trough.at,
                       worst_peak.equity, worst_trough.equity)


def drawdown956(evidence: CashEvidence930, samples: tuple[Sample954, ...],
                 max_age_seconds: int) -> Drawdown956:
    return _drawdown956(curve954(evidence, samples, max_age_seconds))

@dataclass(frozen=True)
class MarkMetrics957:
    opening_equity: Fraction
    closing_equity: Fraction
    window_change: Fraction
    window_return: Fraction
    ending_realized: Fraction
    ending_unrealized: Fraction
    minimum_cash: Fraction
    maximum_receivable: Fraction


def _metrics957(rows: tuple[Equity953, ...], initial_cash: Fraction) -> MarkMetrics957:
    a, b = rows[0], rows[-1]
    if a.equity <= 0:
        raise ValueError("MST_957_POSITIVE_WINDOW_BASE")
    if b.equity - initial_cash != b.realized_pnl + b.unrealized_pnl:
        raise ValueError("MST_957_FINAL_PNL_RECONCILIATION")
    change = b.equity - a.equity
    return MarkMetrics957(a.equity, b.equity, change, change / a.equity,
                          b.realized_pnl, b.unrealized_pnl, min(r.cash for r in rows),
                          max(r.receivable for r in rows))


def metrics957(evidence: CashEvidence930, samples: tuple[Sample954, ...],
               max_age_seconds: int) -> MarkMetrics957:
    return _metrics957(curve954(evidence, samples, max_age_seconds),
                       evidence.replay.plan.buys.budget.config.initial_cash)

from dataclasses import asdict
from .synthetic_constrained_metrics939 import Report948, report948
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class MarkReport958:
    execution: Report948
    rows: tuple[Equity953, ...]
    drawdown: Drawdown956
    metrics: MarkMetrics957
    mark_revisions: tuple[Mark695, ...]
    digest: str
    scope: str = "SYNTHETIC_POST_BUY_OBSERVED_MARKS_ONLY"
    decision: str = "NO_TRADE"
    historical_performance_verified: bool = False
    market_drawdown_verified: bool = False


def report958(evidence: CashEvidence930, samples: tuple[Sample954, ...],
              max_age_seconds: int, *, assume_iid: bool) -> MarkReport958:
    rows = curve954(evidence, samples, max_age_seconds)
    execution = report948(evidence, assume_iid=assume_iid)
    final, cost = rows[-1], execution.equity
    if (final.cash, final.receivable, final.residual_cost, final.realized_pnl) != (
            cost.cash, cost.receivable, cost.residual_cost, cost.realized_pnl):
        raise ValueError("MST_958_EXECUTION_MARK_RECONCILIATION")
    digest = _digest849({"evidence": asdict(evidence), "samples": tuple(asdict(s) for s in samples),
                         "max_age_seconds": max_age_seconds, "assume_iid": assume_iid})
    return MarkReport958(execution, rows, _drawdown956(rows),
                         _metrics957(rows, evidence.replay.plan.buys.budget.config.initial_cash),
                         _revision_inventory955(samples), digest)
