"""Synthetic shared-portfolio full observed equity; no historical or trading authority."""
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from .synthetic_multi_budget969 import MultiTrace976, metrics977


def cutoffs999(trace: MultiTrace976) -> tuple[datetime, ...]:
    metrics977(trace)
    plan = trace.plan
    start, end = plan.config.frozen_utc, plan.cutoff
    if start > end or any(not start <= s.at <= end for s in trace.states):
        raise ValueError("MST_999_EXACT_ACQUISITION_WINDOW")
    times = {start, end, *(s.at for s in trace.states)}
    times.update(p.cutoff for b in plan.books for p in b.replay.study.orders.calendar.pools
                 if start <= p.cutoff <= end)
    return tuple(sorted(times))

from .replay import require_utc
from .synthetic_multi_budget969 import _cash973, _risk974, _active975
from .synthetic_constrained_roundtrip959 import BuyBalance960


def balance1000(trace: MultiTrace976, at: datetime) -> BuyBalance960:
    require_utc(at)
    times = cutoffs999(trace)
    if not times[0] <= at <= times[-1]:
        raise ValueError("MST_1000_EXACT_ACQUISITION_WINDOW")
    row = next(s for s in reversed(trace.states) if s.at <= at)
    cash, reserved = _cash973(trace.plan,row)
    return BuyBalance960(at,cash,reserved,cash-reserved,_risk974(trace.plan,row),
                         sum(b.acquired_shares for b in row.balances),
                         sum((b.spent for b in row.balances),Fraction(0)))

from .synthetic_shared_budget899 import BudgetTrace906, states906
from .synthetic_constrained_roundtrip959 import buy_holdings961
from .synthetic_constrained_mark949 import Holding950


def holdings1001(trace: MultiTrace976, at: datetime) -> tuple[Holding950,...]:
    balance = balance1000(trace,at)
    rows = tuple(h for b in trace.plan.books
                 for h in buy_holdings961(BudgetTrace906(b,states906(b)),at))
    keys = tuple((h.instrument_id,h.venue) for h in rows)
    if keys != tuple(sorted(set(keys))):
        raise ValueError("MST_1001_UNIQUE_HOLDINGS")
    if (sum(h.shares for h in rows),sum((h.cost for h in rows),Fraction(0))) != (
            balance.acquired,balance.acquisition_cost):
        raise ValueError("MST_1001_EXACT_ACQUISITION_RECONCILIATION")
    return rows

from .synthetic_constrained_mark949 import _exact_marks951
from .synthetic_portfolio_actions689 import Mark695


def marks1002(trace: MultiTrace976, at: datetime, marks: tuple[Mark695,...],
              max_age_seconds: int) -> dict[tuple[str,str],Mark695]:
    return _exact_marks951(holdings1001(trace,at),at,marks,max_age_seconds)

from .synthetic_constrained_roundtrip959 import BuyPoint963


def point1003(trace: MultiTrace976, at: datetime, marks: tuple[Mark695,...],
              max_age_seconds: int) -> BuyPoint963:
    holdings = holdings1001(trace,at)
    mapping = _exact_marks951(holdings,at,marks,max_age_seconds)
    units = Fraction(trace.plan.config.unit_multiplier)
    value = sum((h.shares*units*mapping[(h.instrument_id,h.venue)].price for h in holdings),Fraction(0))
    point = BuyPoint963(balance1000(trace,at),value)
    if point.equity != trace.plan.config.initial_cash+point.unrealized_pnl:
        raise ValueError("MST_1003_SHARED_ACQUISITION_EQUITY")
    return point

from .synthetic_constrained_mark949 import Sample954, _revision_inventory955


def curve1004(trace: MultiTrace976, samples: tuple[Sample954,...],
              max_age_seconds: int) -> tuple[BuyPoint963,...]:
    required = cutoffs999(trace)
    if type(samples) is not tuple or not 1 <= len(samples) <= 4096:
        raise ValueError("MST_1004_BOUNDED_SAMPLES")
    for sample in samples:
        if type(sample) is not Sample954:
            raise ValueError("MST_1004_EXACT_SAMPLE")
        require_utc(sample.at)
    times = tuple(s.at for s in samples)
    if times != tuple(sorted(set(times))):
        raise ValueError("MST_1004_STRICT_CLOCK")
    if times[0] != required[0] or times[-1] != required[-1] or not set(required) <= set(times):
        raise ValueError("MST_1004_COMPLETE_CLOCK")
    points = tuple(point1003(trace,s.at,s.marks,max_age_seconds) for s in samples)
    _revision_inventory955(samples)
    return points

from .synthetic_multi_cash979 import MultiCash979
from .synthetic_multi_mark989 import curve994
from .synthetic_constrained_mark949 import Equity953
from .synthetic_constrained_roundtrip959 import _boundary965, _project965


def boundary1005(plan: MultiCash979, buy_samples: tuple[Sample954,...],
                 sell_samples: tuple[Sample954,...], max_age_seconds: int) -> Equity953:
    buy = curve1004(plan.buys,buy_samples,max_age_seconds)
    sell = curve994(plan,sell_samples,max_age_seconds)
    return _boundary965(buy[-1],sell[0],buy_samples[-1],sell_samples[0])

def _roundtrip1006(plan: MultiCash979, buy_samples: tuple[Sample954,...],
                   sell_samples: tuple[Sample954,...], max_age_seconds: int
                   ) -> tuple[tuple[BuyPoint963,...],tuple[Equity953,...]]:
    buy = curve1004(plan.buys,buy_samples,max_age_seconds)
    sell = curve994(plan,sell_samples,max_age_seconds)
    _boundary965(buy[-1],sell[0],buy_samples[-1],sell_samples[0])
    config = plan.buys.plan.config
    initial = Equity953(config.frozen_utc,config.initial_cash,Fraction(0),Fraction(0),Fraction(0),Fraction(0))
    _revision_inventory955(buy_samples+sell_samples[1:])
    return buy,(initial,)+tuple(_project965(p) for p in buy[:-1])+sell


def roundtrip1006(plan: MultiCash979, buy_samples: tuple[Sample954,...],
                  sell_samples: tuple[Sample954,...], max_age_seconds: int) -> tuple[Equity953,...]:
    return _roundtrip1006(plan,buy_samples,sell_samples,max_age_seconds)[1]

from .synthetic_constrained_mark949 import Drawdown956, MarkMetrics957, _drawdown956, _metrics957


@dataclass(frozen=True)
class MultiRoundtripMetrics1007:
    drawdown: Drawdown956
    performance: MarkMetrics957
    minimum_available: Fraction
    peak_reserved: Fraction
    peak_risk: Fraction
    peak_active: int


def _metrics1007(plan: MultiCash979, rows: tuple[Equity953,...]) -> MultiRoundtripMetrics1007:
    budget = metrics977(plan.buys)
    initial = plan.buys.plan.config.initial_cash
    return MultiRoundtripMetrics1007(_drawdown956(rows),_metrics957(rows,initial),
        min(budget.minimum_available,min(r.cash for r in rows)),budget.peak_reserved,
        budget.peak_risk,budget.peak_active)


def metrics1007(plan: MultiCash979, buy_samples: tuple[Sample954,...],
                 sell_samples: tuple[Sample954,...], max_age_seconds: int) -> MultiRoundtripMetrics1007:
    return _metrics1007(plan,roundtrip1006(plan,buy_samples,sell_samples,max_age_seconds))

from dataclasses import asdict
from .synthetic_multi_mark989 import MultiMarkReport998, report998
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class MultiRoundtripReport1008:
    digest: str
    liquidation: MultiMarkReport998
    buy_points: tuple[BuyPoint963,...]
    rows: tuple[Equity953,...]
    metrics: MultiRoundtripMetrics1007
    revisions: tuple[Mark695,...]
    scope: str = "SYNTHETIC_MULTI_BOOK_FULL_ROUNDTRIP_OBSERVED_MARKS_ONLY"
    decision: str = "NO_TRADE"
    historical_performance_verified: bool = False
    market_drawdown_verified: bool = False


def report1008(plan: MultiCash979, buy_samples: tuple[Sample954,...],
               sell_samples: tuple[Sample954,...], max_age_seconds: int) -> MultiRoundtripReport1008:
    buy,rows = _roundtrip1006(plan,buy_samples,sell_samples,max_age_seconds)
    liquidation = report998(plan,sell_samples,max_age_seconds)
    if rows[len(buy):] != liquidation.rows:
        raise ValueError("MST_1008_EXACT_LIQUIDATION_SUFFIX")
    digest = _digest849({"liquidation_digest":liquidation.digest,
        "buy_samples":tuple(asdict(s) for s in buy_samples),"max_age_seconds":max_age_seconds})
    return MultiRoundtripReport1008(digest,liquidation,buy,rows,_metrics1007(plan,rows),
                                    _revision_inventory955(buy_samples+sell_samples[1:]))
