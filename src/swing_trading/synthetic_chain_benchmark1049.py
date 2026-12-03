"""Matched synthetic settled-chain benchmark comparisons; no market authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from fractions import Fraction

from .replay import require_utc
from .synthetic_manifest849 import _id849, _hex849, _digest849
from .synthetic_multi_cycles1029 import Chain1032, Closed1029
from .synthetic_shared_sessions889 import Calendar889
from .synthetic_experiment709 import BootstrapPolicy716, nominal_mean_interval716


@dataclass(frozen=True)
class Benchmark1049:
    baseline_id: str
    definition_sha256: str
    frozen_utc: datetime
    synthetic_only: bool = True

    def __post_init__(self) -> None:
        require_utc(self.frozen_utc)
        if not _id849(self.baseline_id) or not _hex849(self.definition_sha256, 64):
            raise ValueError("MST_1049_EXACT_BASELINE_DEFINITION")
        if self.synthetic_only is not True:
            raise ValueError("MST_1049_SYNTHETIC_ONLY")


@dataclass(frozen=True)
class Study1050:
    primary: Chain1032
    reference: Chain1032
    benchmark: Benchmark1049

    def __post_init__(self) -> None:
        if type(self.primary) is not Chain1032 or type(self.reference) is not Chain1032:
            raise ValueError("MST_1050_EXACT_CHAINS")
        self.primary.__post_init__()
        if self.reference is not self.primary:
            self.reference.__post_init__()
        if type(self.benchmark) is not Benchmark1049:
            raise ValueError("MST_1050_EXACT_BENCHMARK")
        self.benchmark.__post_init__()
        if len(self.primary.cycles) != len(self.reference.cycles):
            raise ValueError("MST_1050_MATCHED_CYCLE_COUNT")
        if self.primary.initial_cash != self.reference.initial_cash:
            raise ValueError("MST_1050_MATCHED_INITIAL_CAPITAL")
        starts = (self.primary.cycles[0].plan.buys.plan.config.frozen_utc,
                  self.reference.cycles[0].plan.buys.plan.config.frozen_utc)
        if self.benchmark.frozen_utc > min(starts):
            raise ValueError("MST_1050_PRE_STUDY_FREEZE")


@dataclass(frozen=True)
class Window1051:
    start: datetime
    buy_cutoff: datetime
    end: datetime


def _window1051(cycle: Closed1029) -> Window1051:
    return Window1051(cycle.plan.buys.plan.config.frozen_utc, cycle.plan.buys.plan.cutoff,
                      cycle.plan.cutoff)


def _scope1051(primary: Closed1029, reference: Closed1029) -> Window1051:
    a, b = primary.plan.buys.plan.config, reference.plan.buys.plan.config
    if _window1051(primary) != _window1051(reference):
        raise ValueError("MST_1051_EXACT_MATCHED_WINDOWS")
    if (a.strategy, a.currency_policy, a.unit_multiplier, a.max_instruments) != (
            b.strategy, b.currency_policy, b.unit_multiplier, b.max_instruments):
        raise ValueError("MST_1051_MATCHED_STRATEGY_SCOPE")
    if a.risk_limit/a.initial_cash != b.risk_limit/b.initial_cash:
        raise ValueError("MST_1051_MATCHED_RISK_FRACTION")
    return _window1051(primary)


def windows1051(study: Study1050) -> tuple[Window1051, ...]:
    if type(study) is not Study1050:
        raise ValueError("MST_1051_EXACT_STUDY")
    study.__post_init__()
    return tuple(_scope1051(a,b) for a,b in zip(study.primary.cycles,study.reference.cycles))


def _markets1052(cycle: Closed1029) -> tuple[tuple[Calendar889, Calendar889], ...]:
    return tuple((b.replay.plan.buys.budget.replay.study.orders.calendar,
                  b.replay.plan.sells.orders.calendar) for b in cycle.plan.books)


def _equal1052(a: tuple[tuple[Calendar889, Calendar889], ...],
               b: tuple[tuple[Calendar889, Calendar889], ...]) -> None:
    if a != b:
        raise ValueError("MST_1052_EXACT_MARKET_AND_COST_EVIDENCE")


def matched1052(study: Study1050) -> tuple[Window1051, ...]:
    rows = windows1051(study)
    for a, b in zip(study.primary.cycles, study.reference.cycles):
        _equal1052(_markets1052(a), _markets1052(b))
    return rows


@dataclass(frozen=True)
class Return1053:
    cycle_index: int
    primary_open: Fraction
    primary_close: Fraction
    reference_open: Fraction
    reference_close: Fraction

    def __post_init__(self) -> None:
        if type(self.cycle_index) is not int or self.cycle_index < 0:
            raise ValueError("MST_1053_EXACT_CYCLE_INDEX")
        cash = (self.primary_open, self.primary_close, self.reference_open, self.reference_close)
        if any(type(x) is not Fraction for x in cash):
            raise ValueError("MST_1053_EXACT_CAPITAL")
        if min(self.primary_open,self.reference_open) <= 0 or min(self.primary_close,self.reference_close) < 0:
            raise ValueError("MST_1053_POSITIVE_OPEN_NONNEGATIVE_CLOSE")

    @property
    def primary_return(self) -> Fraction:
        return self.primary_close/self.primary_open-1

    @property
    def reference_return(self) -> Fraction:
        return self.reference_close/self.reference_open-1

    @property
    def delta(self) -> Fraction:
        return self.primary_return-self.reference_return


def _continuity1054(rows: tuple[Return1053, ...]) -> None:
    if type(rows) is not tuple or not 1 <= len(rows) <= 64:
        raise ValueError("MST_1054_BOUNDED_MATCHED_RETURNS")
    for i, row in enumerate(rows):
        if type(row) is not Return1053 or row.cycle_index != i:
            raise ValueError("MST_1054_EXACT_CYCLE_ORDER")
        row.__post_init__()
    for a,b in zip(rows, rows[1:]):
        if (a.primary_close,a.reference_close) != (b.primary_open,b.reference_open):
            raise ValueError("MST_1054_EXACT_CAPITAL_CONTINUITY")
    if rows[0].primary_open != rows[0].reference_open:
        raise ValueError("MST_1054_EXACT_INITIAL_CAPITAL")


def returns1054(study: Study1050) -> tuple[Return1053, ...]:
    matched1052(study)
    rows = tuple(Return1053(i,a.plan.buys.plan.config.initial_cash,a.settled_cash,
        b.plan.buys.plan.config.initial_cash,a.settled_cash if b is a else b.settled_cash)
        for i,(a,b) in enumerate(zip(study.primary.cycles,study.reference.cycles)))
    _continuity1054(rows)
    return rows


@dataclass(frozen=True)
class Comparison1055:
    primary_compound: Fraction
    reference_compound: Fraction
    compound_delta: Fraction
    mean_cycle_delta: Fraction
    relative_terminal_wealth: Fraction | None


def comparison1055(rows: tuple[Return1053, ...]) -> Comparison1055:
    _continuity1054(rows)
    primary, reference = Fraction(1), Fraction(1)
    for row in rows:
        primary *= 1 + row.primary_return
        reference *= 1 + row.reference_return
    if (primary, reference) != (rows[-1].primary_close/rows[0].primary_open,
                                  rows[-1].reference_close/rows[0].reference_open):
        raise ValueError("MST_1055_EXACT_COMPOUND_RECONCILIATION")
    mean = sum((r.delta for r in rows),Fraction(0))/len(rows)
    return Comparison1055(primary-1,reference-1,primary-reference,mean,
                          primary/reference if reference else None)


@dataclass(frozen=True)
class Support1056:
    wins: int
    losses: int
    ties: int

    @property
    def count(self) -> int:
        return self.wins+self.losses+self.ties

    @property
    def outperformance_fraction(self) -> Fraction:
        return Fraction(self.wins,self.count)


def support1056(rows: tuple[Return1053, ...]) -> Support1056:
    _continuity1054(rows)
    return Support1056(sum(r.delta>0 for r in rows),sum(r.delta<0 for r in rows),
                       sum(r.delta==0 for r in rows))


@dataclass(frozen=True)
class Uncertainty1057:
    sample_count: int
    interval: tuple[Fraction, Fraction] | None
    policy: BootstrapPolicy716
    independence_verified: bool = False


def uncertainty1057(rows: tuple[Return1053, ...], policy: BootstrapPolicy716) -> Uncertainty1057:
    _continuity1054(rows)
    interval = nominal_mean_interval716(tuple(r.delta for r in rows),policy)
    return Uncertainty1057(len(rows),interval,policy)

@dataclass(frozen=True)
class BenchmarkReport1058:
    digest: str
    baseline_id: str
    windows: tuple[Window1051, ...]
    rows: tuple[Return1053, ...]
    comparison: Comparison1055
    support: Support1056
    uncertainty: Uncertainty1057
    scope: str = "SYNTHETIC_MATCHED_SETTLED_CAPITAL_ONLY"
    historical_performance_verified: bool = False
    market_benchmark_verified: bool = False
    decision: str = "NO_TRADE"


def report1058(study: Study1050, policy: BootstrapPolicy716) -> BenchmarkReport1058:
    rows = returns1054(study)
    windows = tuple(_window1051(c) for c in study.primary.cycles)
    comparison = comparison1055(rows)
    support = support1056(rows)
    uncertainty = uncertainty1057(rows, policy)
    if (rows[-1].primary_close,rows[-1].reference_close) != (
            study.primary.final_cash,study.reference.final_cash):
        raise ValueError("MST_1058_EXACT_TERMINAL_CAPITAL")
    digest = _digest849({"study":asdict(study),"policy":asdict(policy)})
    return BenchmarkReport1058(digest,study.benchmark.baseline_id,windows,rows,
                               comparison,support,uncertainty)
