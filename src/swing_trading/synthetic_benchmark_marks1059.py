"""Matched synthetic observed equity benchmark; no market drawdown authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from fractions import Fraction

from .replay import require_utc
from .synthetic_chain_benchmark1049 import Study1050, matched1052, Return1053, Comparison1055, comparison1055
from .synthetic_multi_cycles1029 import CycleMarks1037, ChainMarked1037, marked1037
from .synthetic_constrained_mark949 import Sample954, Equity953, Drawdown956, _revision_inventory955
from .synthetic_portfolio_actions689 import Mark695
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class PairedMarks1059:
    primary: tuple[CycleMarks1037, ...]
    reference: tuple[CycleMarks1037, ...]

    def __post_init__(self) -> None:
        if type(self.primary) is not tuple or type(self.reference) is not tuple:
            raise ValueError("MST_1059_TYPED_MARK_INVENTORY")
        if not 1 <= len(self.primary) == len(self.reference) <= 64:
            raise ValueError("MST_1059_MATCHED_CYCLE_COUNT")
        for a,b in zip(self.primary,self.reference):
            if type(a) is not CycleMarks1037 or type(b) is not CycleMarks1037:
                raise ValueError("MST_1059_EXACT_CYCLE_MARKS")
            if type(a.max_age_seconds) is not int or type(b.max_age_seconds) is not int:
                raise ValueError("MST_1059_TYPED_FRESHNESS")
            if a.max_age_seconds != b.max_age_seconds or a.max_age_seconds < 0:
                raise ValueError("MST_1059_COMMON_FRESHNESS_POLICY")


def _clock1060(samples: tuple[Sample954, ...]) -> tuple[datetime, ...]:
    if type(samples) is not tuple or not 1 <= len(samples) <= 4096:
        raise ValueError("MST_1060_BOUNDED_SAMPLE_CLOCK")
    if any(type(s) is not Sample954 for s in samples):
        raise ValueError("MST_1060_EXACT_SAMPLE")
    times = tuple(s.at for s in samples)
    for at in times:
        require_utc(at)
    if times != tuple(sorted(set(times))):
        raise ValueError("MST_1060_STRICT_PHASE_CLOCK")
    return times


def clocks1060(pair: PairedMarks1059) -> tuple[tuple[tuple[datetime,...],tuple[datetime,...]], ...]:
    if type(pair) is not PairedMarks1059:
        raise ValueError("MST_1060_EXACT_PAIRED_MARKS")
    pair.__post_init__()
    result = []
    for a,b in zip(pair.primary,pair.reference):
        buy,sell = _clock1060(a.buy),_clock1060(a.sell)
        if (buy,sell) != (_clock1060(b.buy),_clock1060(b.sell)) or buy[-1] != sell[0]:
            raise ValueError("MST_1060_MATCHED_PHASE_CLOCK")
        result.append((buy,sell))
    return tuple(result)


def _marks1061(sample: Sample954) -> dict[tuple[str,str],Mark695]:
    if type(sample.marks) is not tuple:
        raise ValueError("MST_1061_TYPED_MARKS")
    found: dict[tuple[str,str],Mark695] = {}
    for m in sample.marks:
        if type(m) is not Mark695:
            raise ValueError("MST_1061_EXACT_MARK")
        m.__post_init__()
        k = (m.instrument_id,m.venue)
        if k in found:
            raise ValueError("MST_1061_DUPLICATE_MARK_SCOPE")
        found[k] = m
    return found


def evidence1061(pair: PairedMarks1059) -> tuple[Mark695,...]:
    clocks1060(pair)
    all_samples: list[Sample954] = []
    for a,b in zip(pair.primary,pair.reference):
        for x,y in zip(a.buy+a.sell,b.buy+b.sell):
            left,right = _marks1061(x),_marks1061(y)
            if any(left[k] != right[k] for k in left.keys() & right.keys()):
                raise ValueError("MST_1061_EXACT_COMMON_RAW_MARK")
            all_samples.extend((x,y))
    return _revision_inventory955(tuple(all_samples))


@dataclass(frozen=True)
class Paths1062:
    primary: ChainMarked1037
    reference: ChainMarked1037
    revisions: tuple[Mark695,...]


def marked1062(study: Study1050, pair: PairedMarks1059) -> Paths1062:
    windows = matched1052(study)
    revisions = evidence1061(pair)
    if len(pair.primary) != len(windows):
        raise ValueError("MST_1062_EXACT_STUDY_MARK_INVENTORY")
    a = marked1037(study.primary,pair.primary)
    b = a if study.primary is study.reference and pair.primary is pair.reference else marked1037(study.reference,pair.reference)
    return Paths1062(a,b,revisions)


@dataclass(frozen=True)
class Point1063:
    cycle_index: int
    ordinal: int
    primary: Equity953
    reference: Equity953


def _points1063(a: tuple[Equity953,...], b: tuple[Equity953,...], cycle_index: int) -> tuple[Point1063,...]:
    if type(a) is not tuple or type(b) is not tuple or not a or len(a) != len(b):
        raise ValueError("MST_1063_EXACT_ROW_INVENTORY")
    points = []
    for i,(x,y) in enumerate(zip(a,b)):
        if type(x) is not Equity953 or type(y) is not Equity953 or x.at != y.at:
            raise ValueError("MST_1063_EXACT_ROW_CLOCK")
        require_utc(x.at)
        if min(x.equity,y.equity)<0:
            raise ValueError("MST_1063_NONNEGATIVE_EQUITY")
        points.append(Point1063(cycle_index,i,x,y))
    if any(x.at>y.at for x,y in zip(a,a[1:])):
        raise ValueError("MST_1063_NONDECREASING_CLOCK")
    return tuple(points)


def points1063(paths: Paths1062) -> tuple[Point1063,...]:
    if type(paths) is not Paths1062:
        raise ValueError("MST_1063_EXACT_PATHS")
    a,b = paths.primary,paths.reference
    if not a.reports or len(a.reports)!=len(b.reports):
        raise ValueError("MST_1063_EXACT_REPORT_INVENTORY")
    points = tuple(p for i,(x,y) in enumerate(zip(a.reports,b.reports)) for p in _points1063(x.rows,y.rows,i))
    if tuple(p.primary for p in points)!=a.rows or tuple(p.reference for p in points)!=b.rows:
        raise ValueError("MST_1063_EXACT_FLATTENED_PATH")
    return points


@dataclass(frozen=True)
class Relative1064:
    cycle_index: int
    ordinal: int
    at: datetime
    primary_return: Fraction
    reference_return: Fraction
    active_return: Fraction
    relative_wealth: Fraction | None


def _relative1064(points: tuple[Point1063,...]) -> tuple[Relative1064,...]:
    if not points:
        raise ValueError("MST_1064_NONEMPTY_PATH")
    initial = points[0].primary.equity
    if initial<=0 or initial!=points[0].reference.equity:
        raise ValueError("MST_1064_COMMON_POSITIVE_INITIAL_CAPITAL")
    result = []
    for p in points:
        a,b = p.primary.equity,p.reference.equity
        result.append(Relative1064(p.cycle_index,p.ordinal,p.primary.at,a/initial-1,b/initial-1,
                                   (a-b)/initial,a/b if b else None))
    return tuple(result)


def relative1064(paths: Paths1062) -> tuple[Relative1064,...]:
    return _relative1064(points1063(paths))


from .synthetic_constrained_mark949 import _drawdown956


@dataclass(frozen=True)
class Risk1065:
    primary: Drawdown956
    reference: Drawdown956

    @property
    def drawdown_delta(self) -> Fraction:
        return self.primary.maximum-self.reference.maximum


def _risk1065(points: tuple[Point1063,...]) -> Risk1065:
    if not points:
        raise ValueError("MST_1065_NONEMPTY_PATH")
    return Risk1065(_drawdown956(tuple(p.primary for p in points)),
                    _drawdown956(tuple(p.reference for p in points)))


def risk1065(paths: Paths1062) -> Risk1065:
    r = _risk1065(points1063(paths))
    if (r.primary,r.reference) != (paths.primary.drawdown,paths.reference.drawdown):
        raise ValueError("MST_1065_EXACT_REPLAY_DRAWDOWN")
    return r


@dataclass(frozen=True)
class Extrema1066:
    minimum: Relative1064
    maximum: Relative1064


def _extrema1066(rows: tuple[Relative1064,...]) -> Extrema1066:
    if not rows:
        raise ValueError("MST_1066_NONEMPTY_ACTIVE_PATH")
    return Extrema1066(min(rows,key=lambda r:r.active_return),
                       max(rows,key=lambda r:r.active_return))


def extrema1066(paths: Paths1062) -> Extrema1066:
    return _extrema1066(relative1064(paths))


@dataclass(frozen=True)
class CycleRisk1067:
    returns: Return1053
    risk: Risk1065


def cycles1067(paths: Paths1062) -> tuple[CycleRisk1067,...]:
    points1063(paths)
    result = []
    for i,(a,b) in enumerate(zip(paths.primary.reports,paths.reference.reports)):
        returns = Return1053(i,a.rows[0].equity,a.rows[-1].equity,
                              b.rows[0].equity,b.rows[-1].equity)
        risk = _risk1065(_points1063(a.rows,b.rows,i))
        if (risk.primary,risk.reference) != (a.metrics.drawdown,b.metrics.drawdown):
            raise ValueError("MST_1067_EXACT_CYCLE_DRAWDOWN")
        result.append(CycleRisk1067(returns,risk))
    comparison1055(tuple(r.returns for r in result))
    return tuple(result)

@dataclass(frozen=True)
class MarkedBenchmark1068:
    digest: str
    baseline_id: str
    path: tuple[Relative1064,...]
    risk: Risk1065
    extrema: Extrema1066
    cycles: tuple[CycleRisk1067,...]
    comparison: Comparison1055
    revisions: tuple[Mark695,...]
    scope: str = "SYNTHETIC_MATCHED_OBSERVED_EQUITY_ONLY"
    historical_performance_verified: bool = False
    market_drawdown_verified: bool = False
    decision: str = "NO_TRADE"


def report1068(study: Study1050, pair: PairedMarks1059) -> MarkedBenchmark1068:
    paths = marked1062(study,pair)
    rows = relative1064(paths)
    risk = risk1065(paths)
    cycles = cycles1067(paths)
    comp = comparison1055(tuple(r.returns for r in cycles))
    if (rows[-1].primary_return,rows[-1].reference_return,rows[-1].active_return) != (
            comp.primary_compound,comp.reference_compound,comp.compound_delta):
        raise ValueError("MST_1068_EXACT_SETTLED_RETURN_RECONCILIATION")
    digest = _digest849({"study":asdict(study),"marks":asdict(pair)})
    return MarkedBenchmark1068(digest,study.benchmark.baseline_id,rows,risk,_extrema1066(rows),
                               cycles,comp,paths.revisions)
