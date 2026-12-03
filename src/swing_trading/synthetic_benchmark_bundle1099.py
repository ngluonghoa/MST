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
