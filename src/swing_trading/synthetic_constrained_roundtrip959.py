"""Synthetic constrained acquisition-to-liquidation valuation; no historical or trade authority."""
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from .synthetic_shared_budget899 import BudgetTrace906, metrics907


def buy_cutoffs959(trace: BudgetTrace906) -> tuple[datetime, ...]:
    metrics907(trace)
    budget = trace.budget
    start = budget.config.frozen_utc
    calendar = budget.replay.study.orders.calendar
    end = calendar.cutoff
    if not start <= end or any(not start <= s.at <= end for s in trace.states):
        raise ValueError("MST_959_EXACT_BUY_WINDOW")
    times = {start, end, *(s.at for s in trace.states)}
    times.update(p.cutoff for p in calendar.pools if start <= p.cutoff <= end)
    return tuple(sorted(times))

from .replay import require_utc


@dataclass(frozen=True)
class BuyBalance960:
    at: datetime
    cash: Fraction
    reserved: Fraction
    available: Fraction
    risk: Fraction
    acquired: int
    acquisition_cost: Fraction


def balance960(trace: BudgetTrace906, at: datetime) -> BuyBalance960:
    require_utc(at)
    times = buy_cutoffs959(trace)
    if not times[0] <= at <= times[-1]:
        raise ValueError("MST_960_OUTSIDE_BUY_WINDOW")
    state = next(s for s in reversed(trace.states) if s.at <= at)
    b = trace.budget
    cash = state.cash(b.config)
    reserved = state.reserved(b.risks)
    return BuyBalance960(at, cash, reserved, cash - reserved, state.risk(b.risks),
                         sum(x.acquired_shares for x in state.balances),
                         sum((x.spent for x in state.balances), Fraction(0)))

from .synthetic_shared_sale909 import lots909
from .synthetic_constrained_mark949 import Holding950


def buy_holdings961(trace: BudgetTrace906, at: datetime) -> tuple[Holding950, ...]:
    balance = balance960(trace, at)
    quantities: dict[tuple[str, str], int] = {}
    costs: dict[tuple[str, str], Fraction] = {}
    for lot in lots909(trace):
        f = lot.acquisition
        if f.known_utc > at:
            continue
        key = (f.instrument_id, f.venue)
        quantities[key] = quantities.get(key, 0) + f.shares
        costs[key] = costs.get(key, Fraction(0)) + lot.cost
    rows = tuple(Holding950(*k, quantities[k], costs[k]) for k in sorted(quantities))
    if (sum(r.shares for r in rows), sum((r.cost for r in rows), Fraction(0))) != (
            balance.acquired, balance.acquisition_cost):
        raise ValueError("MST_961_EXACT_ACQUIRED_INVENTORY")
    return rows

from .synthetic_constrained_mark949 import _exact_marks951
from .synthetic_portfolio_actions689 import Mark695


def buy_marks962(trace: BudgetTrace906, at: datetime, marks: tuple[Mark695, ...],
                 max_age_seconds: int) -> dict[tuple[str, str], Mark695]:
    return _exact_marks951(buy_holdings961(trace, at), at, marks, max_age_seconds)

@dataclass(frozen=True)
class BuyPoint963:
    balance: BuyBalance960
    marked_value: Fraction

    @property
    def equity(self) -> Fraction:
        return self.balance.cash + self.marked_value

    @property
    def unrealized_pnl(self) -> Fraction:
        return self.marked_value - self.balance.acquisition_cost


def buy_point963(trace: BudgetTrace906, at: datetime, marks: tuple[Mark695, ...],
                 max_age_seconds: int) -> BuyPoint963:
    mapping = buy_marks962(trace, at, marks, max_age_seconds)
    h = buy_holdings961(trace, at)
    units = Fraction(trace.budget.config.unit_multiplier)
    value = sum((x.shares * units * mapping[(x.instrument_id, x.venue)].price for x in h), Fraction(0))
    point = BuyPoint963(balance960(trace, at), value)
    if point.equity != trace.budget.config.initial_cash + point.unrealized_pnl:
        raise ValueError("MST_963_EXACT_ACQUISITION_EQUITY")
    return point

from .synthetic_constrained_mark949 import Sample954, _revision_inventory955


def buy_curve964(trace: BudgetTrace906, samples: tuple[Sample954, ...],
                  max_age_seconds: int) -> tuple[BuyPoint963, ...]:
    required = buy_cutoffs959(trace)
    if type(samples) is not tuple or not 1 <= len(samples) <= 4096:
        raise ValueError("MST_964_BOUNDED_BUY_SAMPLES")
    for s in samples:
        if type(s) is not Sample954:
            raise ValueError("MST_964_TYPED_BUY_SAMPLE")
        require_utc(s.at)
    times = tuple(s.at for s in samples)
    if times != tuple(sorted(set(times))):
        raise ValueError("MST_964_STRICT_BUY_CHRONOLOGY")
    if times[0] != required[0] or times[-1] != required[-1] or not set(required) <= set(times):
        raise ValueError("MST_964_EXACT_BUY_TRANSITION_COVERAGE")
    points = tuple(buy_point963(trace, s.at, s.marks, max_age_seconds) for s in samples)
    _revision_inventory955(samples)
    return points

from .synthetic_constrained_cash929 import CashEvidence930
from .synthetic_constrained_mark949 import Equity953, curve954


def _project965(point: BuyPoint963) -> Equity953:
    b = point.balance
    return Equity953(b.at, b.cash, Fraction(0), b.acquisition_cost,
                     point.marked_value, Fraction(0))


def _boundary965(buy: BuyPoint963, sell: Equity953,
                 before: Sample954, after: Sample954) -> Equity953:
    if buy.balance.reserved != 0 or _project965(buy) != sell:
        raise ValueError("MST_965_EXACT_PHASE_EQUITY")
    left = {(m.instrument_id, m.venue): m for m in before.marks}
    right = {(m.instrument_id, m.venue): m for m in after.marks}
    if before.at != after.at or left != right:
        raise ValueError("MST_965_IDENTICAL_BOUNDARY_MARKS")
    return sell


def boundary965(evidence: CashEvidence930, buy_samples: tuple[Sample954, ...],
                sell_samples: tuple[Sample954, ...], max_age_seconds: int) -> Equity953:
    buy = buy_curve964(evidence.replay.plan.buys, buy_samples, max_age_seconds)
    sell = curve954(evidence, sell_samples, max_age_seconds)
    return _boundary965(buy[-1], sell[0], buy_samples[-1], sell_samples[0])

def _roundtrip966(evidence: CashEvidence930, buy_samples: tuple[Sample954, ...],
                  sell_samples: tuple[Sample954, ...], max_age_seconds: int
                  ) -> tuple[tuple[BuyPoint963, ...], tuple[Equity953, ...]]:
    trace = evidence.replay.plan.buys
    buy = buy_curve964(trace, buy_samples, max_age_seconds)
    sell = curve954(evidence, sell_samples, max_age_seconds)
    _boundary965(buy[-1], sell[0], buy_samples[-1], sell_samples[0])
    # Baseline precedes all events, even when the first fill shares its timestamp.
    initial = Equity953(trace.budget.config.frozen_utc, trace.budget.config.initial_cash,
                        Fraction(0), Fraction(0), Fraction(0), Fraction(0))
    _revision_inventory955(buy_samples + sell_samples[1:])
    return buy, (initial,) + tuple(_project965(p) for p in buy[:-1]) + sell


def roundtrip_curve966(evidence: CashEvidence930, buy_samples: tuple[Sample954, ...],
                       sell_samples: tuple[Sample954, ...],
                       max_age_seconds: int) -> tuple[Equity953, ...]:
    return _roundtrip966(evidence, buy_samples, sell_samples, max_age_seconds)[1]

from .synthetic_constrained_mark949 import Drawdown956, MarkMetrics957, _drawdown956, _metrics957


@dataclass(frozen=True)
class RoundtripMetrics967:
    drawdown: Drawdown956
    performance: MarkMetrics957
    minimum_available_cash: Fraction
    peak_acquisition_reserved: Fraction
    peak_acquisition_risk: Fraction


def _roundtrip_metrics967(trace: BudgetTrace906, rows: tuple[Equity953, ...]) -> RoundtripMetrics967:
    budget = trace.budget
    available = min(p.cash(budget.config) - p.reserved(budget.risks) for p in trace.states)
    return RoundtripMetrics967(_drawdown956(rows), _metrics957(rows, budget.config.initial_cash),
        min(available, min(r.cash for r in rows)),
        max(p.reserved(budget.risks) for p in trace.states),
        max(p.risk(budget.risks) for p in trace.states))


def roundtrip_metrics967(evidence: CashEvidence930, buy_samples: tuple[Sample954, ...],
                         sell_samples: tuple[Sample954, ...],
                         max_age_seconds: int) -> RoundtripMetrics967:
    _, rows = _roundtrip966(evidence, buy_samples, sell_samples, max_age_seconds)
    return _roundtrip_metrics967(evidence.replay.plan.buys, rows)

from dataclasses import asdict
from .synthetic_constrained_mark949 import MarkReport958, report958
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class RoundtripReport968:
    liquidation: MarkReport958
    buy_points: tuple[BuyPoint963, ...]
    rows: tuple[Equity953, ...]
    metrics: RoundtripMetrics967
    mark_revisions: tuple[Mark695, ...]
    digest: str
    scope: str = "SYNTHETIC_CONSTRAINED_FULL_ROUNDTRIP_OBSERVED_MARKS_ONLY"
    decision: str = "NO_TRADE"
    historical_performance_verified: bool = False
    market_drawdown_verified: bool = False


def roundtrip_report968(evidence: CashEvidence930, buy_samples: tuple[Sample954, ...],
                        sell_samples: tuple[Sample954, ...], max_age_seconds: int,
                        *, assume_iid: bool) -> RoundtripReport968:
    buy, rows = _roundtrip966(evidence, buy_samples, sell_samples, max_age_seconds)
    liquidation = report958(evidence, sell_samples, max_age_seconds, assume_iid=assume_iid)
    if rows[len(buy):] != liquidation.rows:
        raise ValueError("MST_968_EXACT_LIQUIDATION_SUFFIX")
    metrics = _roundtrip_metrics967(evidence.replay.plan.buys, rows)
    revisions = _revision_inventory955(buy_samples + sell_samples[1:])
    digest = _digest849({"liquidation_digest": liquidation.digest,
        "buy_samples": tuple(asdict(s) for s in buy_samples),
        "max_age_seconds": max_age_seconds, "assume_iid": assume_iid})
    return RoundtripReport968(liquidation, buy, rows, metrics, revisions, digest)
