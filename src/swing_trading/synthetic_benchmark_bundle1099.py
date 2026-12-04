"""Integrated synthetic benchmark evidence, never trade or market authority."""
from dataclasses import dataclass

from .synthetic_chain_benchmark1049 import Study1050, matched1052
from .synthetic_benchmark_marks1059 import PairedMarks1059, evidence1061
from .synthetic_benchmark_regime1089 import PairedRegime1089
from .synthetic_experiment709 import BootstrapPolicy716


@dataclass(frozen=True)
class ReviewInput1099:
    study: Study1050
    marks: PairedMarks1059
    regimes: PairedRegime1089
    policy: BootstrapPolicy716

    def __post_init__(self) -> None:
        matched1052(self.study)
        if type(self.regimes) is not PairedRegime1089 or self.regimes.study != self.study:
            raise ValueError("MST_1099_EXACT_REGIME_BINDING")
        self.regimes.__post_init__()
        evidence1061(self.marks)
        if len(self.marks.primary) != len(self.study.primary.cycles):
            raise ValueError("MST_1099_EXACT_MARK_INVENTORY")
        if type(self.policy) is not BootstrapPolicy716:
            raise ValueError("MST_1099_EXACT_BOOTSTRAP_POLICY")
        self.policy.__post_init__()


from .synthetic_chain_benchmark1049 import BenchmarkReport1058, report1058
from .synthetic_benchmark_marks1059 import MarkedBenchmark1068, report1068
from .synthetic_benchmark_execution1069 import ExecutionReport1078, report1078
from .synthetic_benchmark_cost1079 import CostReport1088, report1088
from .synthetic_benchmark_regime1089 import PairedRegimeReport1098, report1098


@dataclass(frozen=True)
class Views1100:
    settled: BenchmarkReport1058
    marked: MarkedBenchmark1068
    execution: ExecutionReport1078
    costs: CostReport1088
    regimes: PairedRegimeReport1098


def views1100(inputs: ReviewInput1099) -> Views1100:
    if type(inputs) is not ReviewInput1099:
        raise ValueError("MST_1100_EXACT_REVIEW_INPUT")
    inputs.__post_init__()
    s,p = inputs.study,inputs.policy
    return Views1100(report1058(s,p),report1068(s,inputs.marks),report1078(s,p),
                     report1088(s),report1098(inputs.regimes,p))


from fractions import Fraction


def returns1101(views: Views1100) -> Fraction:
    a,b = views.settled,views.marked
    if tuple(c.returns for c in b.cycles) != a.rows or a.comparison != b.comparison:
        raise ValueError("MST_1101_EXACT_CYCLE_RETURN")
    if not b.path:
        raise ValueError("MST_1101_NONEMPTY_MARKED_PATH")
    end = b.path[-1]
    if (end.primary_return,end.reference_return,end.active_return) != (
            a.comparison.primary_compound,a.comparison.reference_compound,a.comparison.compound_delta):
        raise ValueError("MST_1101_EXACT_TERMINAL_RETURN")
    return end.active_return


def cost1102(views: Views1100) -> Fraction:
    p = views.costs.paired
    rows = views.settled.rows
    if not rows or len(p.primary.cycles)!=len(rows) or len(p.reference.cycles)!=len(rows):
        raise ValueError("MST_1102_EXACT_COST_CYCLE_INVENTORY")
    for arm, opens, closes in ((p.primary,tuple(r.primary_open for r in rows),tuple(r.primary_close for r in rows)),
                               (p.reference,tuple(r.reference_open for r in rows),tuple(r.reference_close for r in rows))):
        if arm.initial_cash!=opens[0] or arm.totals.net_pnl!=closes[-1]-opens[0]:
            raise ValueError("MST_1102_EXACT_ARM_CASH")
        for c,start,end in zip(arm.cycles,opens,closes):
            t = c.totals
            if t.gross_pnl-t.total_cost!=t.net_pnl or t.net_pnl!=end-start:
                raise ValueError("MST_1102_EXACT_CYCLE_CASH")
    if p.delta.net_return_delta!=returns1101(views):
        raise ValueError("MST_1102_EXACT_NET_RETURN")
    return p.delta.net_return_delta


def outcomes1103(views: Views1100) -> tuple[int,int]:
    e,p,r = views.execution,views.costs.paired,views.regimes
    primary = sum(x.primary.coverage.closed_lots for x in r.support)
    reference = sum(x.reference.coverage.closed_lots for x in r.support)
    if (primary,reference)!=(e.outcomes.primary.count,e.outcomes.reference.count):
        raise ValueError("MST_1103_EXACT_REGIME_LOT_COUNTS")
    for q, count, net in ((e.quality.primary,primary,p.primary.totals.net_pnl),
                          (e.quality.reference,reference,p.reference.totals.net_pnl)):
        if q.closed_count!=count:
            raise ValueError("MST_1103_EXACT_QUALITY_COUNTS")
        if q.gross_positive_net_pnl-q.gross_negative_net_pnl_magnitude!=net:
            raise ValueError("MST_1103_EXACT_REALIZED_PNL")
    return primary,reference


from .vn_backtest_execution_fixture import VNAction


def shares1104(views: Views1100) -> tuple[int,int]:
    e,p,r = views.execution,views.costs.paired,views.regimes
    primary = sum(x.primary.coverage.realized_shares for x in r.support)
    reference = sum(x.reference.coverage.realized_shares for x in r.support)
    for count, orders, arm, duration in ((primary,e.execution.primary,p.primary,e.holding.primary),
                                        (reference,e.execution.reference,p.reference,e.holding.reference)):
        buy = sum(x.fill.shares for c in arm.cycles for x in c.rows if x.fill.action is VNAction.BUY)
        sell = sum(x.fill.shares for c in arm.cycles for x in c.rows if x.fill.action is VNAction.EXIT_LONG_SELL)
        if count!=buy or count!=sell or count!=orders.buy.executed_shares or count!=orders.sell.executed_shares:
            raise ValueError("MST_1104_EXACT_SHARE_INVENTORY")
        if duration.remaining_shares or duration.realized_shares!=count:
            raise ValueError("MST_1104_EXACT_SETTLED_HOLDING")
    return primary,reference


from .synthetic_benchmark_execution1069 import _holding1073


def holding1105(views: Views1100) -> tuple[Fraction | None,Fraction | None]:
    expected = views.execution.holding
    rows = views.regimes.holding
    a = _holding1073(tuple(x.primary for x in rows))
    b = _holding1073(tuple(x.reference for x in rows))
    if (a,b)!=(expected.primary,expected.reference):
        raise ValueError("MST_1105_EXACT_WEIGHTED_HOLDING")
    return a.weighted_mean_seconds,b.weighted_mean_seconds


def regime1106(views: Views1100) -> Fraction:
    rows = views.settled.rows
    p = views.costs.paired
    a = sum((r.primary_pnl for r in views.regimes.pnl),Fraction(0))
    b = sum((r.reference_pnl for r in views.regimes.pnl),Fraction(0))
    if (a,b)!=(p.primary.totals.net_pnl,p.reference.totals.net_pnl):
        raise ValueError("MST_1106_EXACT_REGIME_PNL")
    for row in rows:
        subset = tuple(r for r in views.regimes.contributions if r.index==row.cycle_index)
        actual = (sum((r.primary_pnl for r in subset),Fraction(0)),
                  sum((r.reference_pnl for r in subset),Fraction(0)))
        if actual!=(row.primary_close-row.primary_open,row.reference_close-row.reference_open):
            raise ValueError("MST_1106_EXACT_CYCLE_REGIME_CASH")
    effect = sum((r.return_delta for r in views.regimes.pnl),Fraction(0))
    if effect!=cost1102(views):
        raise ValueError("MST_1106_EXACT_REGIME_RETURN")
    return effect


from dataclasses import asdict
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class Review1107:
    input_digest: str
    digest: str
    baseline_id: str
    views: Views1100
    active_return: Fraction
    closed_lots: tuple[int,int]
    realized_shares: tuple[int,int]
    holding_seconds: tuple[Fraction | None,Fraction | None]
    scope: str = "SYNTHETIC_MATCHED_RECONCILED_REVIEW_ONLY"
    historical_performance_verified: bool = False
    decision: str = "NO_TRADE"


def review1107(inputs: ReviewInput1099) -> Review1107:
    v = views1100(inputs)
    active = regime1106(v)
    closed,shares,holding = outcomes1103(v),shares1104(v),holding1105(v)
    input_digest = _digest849(asdict(inputs))
    digest = _digest849({"input":input_digest,"views":asdict(v)})
    return Review1107(input_digest,digest,inputs.study.benchmark.baseline_id,
                      v,active,closed,shares,holding)


def verify1108(inputs: ReviewInput1099, supplied: Review1107) -> Review1107:
    if type(supplied) is not Review1107:
        raise ValueError("MST_1108_EXACT_REVIEW_TYPE")
    if supplied.input_digest!=_digest849(asdict(inputs)):
        raise ValueError("MST_1108_EXACT_INPUT_DIGEST")
    actual = review1107(inputs)
    if actual!=supplied:
        raise ValueError("MST_1108_EXACT_REBUILT_REVIEW")
    return actual
