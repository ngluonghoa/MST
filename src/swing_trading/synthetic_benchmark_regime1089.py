"""Synthetic matched benchmark entry-regime comparison; no market classification authority."""
from dataclasses import dataclass
from fractions import Fraction

from .synthetic_chain_benchmark1049 import Study1050, matched1052
from .synthetic_chain_regime1039 import ChainRegime1039


@dataclass(frozen=True)
class PairedRegime1089:
    study: Study1050
    primary: ChainRegime1039
    reference: ChainRegime1039

    def __post_init__(self) -> None:
        matched1052(self.study)
        if type(self.primary) is not ChainRegime1039 or type(self.reference) is not ChainRegime1039:
            raise ValueError("MST_1089_EXACT_REGIME_STUDIES")
        if self.primary.chain!=self.study.primary or self.reference.chain!=self.study.reference:
            raise ValueError("MST_1089_EXACT_ARM_BINDING")
        self.primary.__post_init__()
        if self.primary is not self.reference:
            self.reference.__post_init__()
        for a,b in zip(self.primary.studies,self.reference.studies):
            if a.protocol!=b.protocol or a.observations!=b.observations:
                raise ValueError("MST_1089_IDENTICAL_FROZEN_REGIME_EVIDENCE")


from .synthetic_chain_regime1039 import Report1048, report1048
from .synthetic_multi_regime1019 import Regime1019


@dataclass(frozen=True)
class Reports1090:
    primary: Report1048
    reference: Report1048


def reports1090(pair: PairedRegime1089) -> Reports1090:
    if type(pair) is not PairedRegime1089:
        raise ValueError("MST_1090_EXACT_PAIR")
    pair.__post_init__()
    a = report1048(pair.primary)
    b = a if pair.primary is pair.reference else report1048(pair.reference)
    if a.evidence!=b.evidence:
        raise ValueError("MST_1090_EXACT_COMMON_OBSERVATIONS")
    for r in (a,b):
        expected = tuple(Regime1019)
        if tuple(x.coverage.regime for x in r.support)!=expected:
            raise ValueError("MST_1090_EXACT_SUPPORT_LABELS")
        if tuple(x.regime for x in r.outcomes)!=expected or tuple(x.regime for x in r.holding)!=expected:
            raise ValueError("MST_1090_EXACT_METRIC_LABELS")
    return Reports1090(a,b)


from .synthetic_chain_regime1039 import Support1043


@dataclass(frozen=True)
class SupportDelta1091:
    regime: Regime1019
    primary: Support1043
    reference: Support1043
    closed_lot_delta: int
    realized_share_delta: int
    supporting_cycle_delta: int
    both_supported: bool


def support1091(reports: Reports1090) -> tuple[SupportDelta1091,...]:
    a,b = reports.primary.support,reports.reference.support
    if tuple(x.coverage.regime for x in a)!=tuple(Regime1019) or tuple(x.coverage.regime for x in b)!=tuple(Regime1019):
        raise ValueError("MST_1091_EXACT_REGIME_SUPPORT")
    return tuple(SupportDelta1091(x.coverage.regime,x,y,
        x.coverage.closed_lots-y.coverage.closed_lots,x.coverage.realized_shares-y.coverage.realized_shares,
        x.supporting_cycles-y.supporting_cycles,bool(x.coverage.closed_lots and y.coverage.closed_lots))
        for x,y in zip(a,b))


@dataclass(frozen=True)
class RegimePnL1092:
    regime: Regime1019
    primary_pnl: Fraction
    reference_pnl: Fraction
    return_delta: Fraction


def pnl1092(reports: Reports1090, capital: Fraction) -> tuple[RegimePnL1092,...]:
    if type(capital) is not Fraction or capital<=0:
        raise ValueError("MST_1092_COMMON_POSITIVE_CAPITAL")
    a,b = reports.primary.outcomes,reports.reference.outcomes
    if tuple(x.regime for x in a)!=tuple(Regime1019) or tuple(x.regime for x in b)!=tuple(Regime1019):
        raise ValueError("MST_1092_EXACT_OUTCOME_LABELS")
    return tuple(RegimePnL1092(x.regime,x.realized_pnl,y.realized_pnl,
        (x.realized_pnl-y.realized_pnl)/capital) for x,y in zip(a,b))


from .synthetic_benchmark_execution1069 import _delta1072


@dataclass(frozen=True)
class RegimeQuality1093:
    regime: Regime1019
    primary_closed: int
    reference_closed: int
    expectancy_delta: Fraction | None
    profit_factor_delta: Fraction | None
    win_rate_delta: Fraction | None


def quality1093(reports: Reports1090) -> tuple[RegimeQuality1093,...]:
    a,b = reports.primary.outcomes,reports.reference.outcomes
    if tuple(x.regime for x in a)!=tuple(Regime1019) or tuple(x.regime for x in b)!=tuple(Regime1019):
        raise ValueError("MST_1093_EXACT_OUTCOME_LABELS")
    return tuple(RegimeQuality1093(x.regime,x.quality.closed_count,y.quality.closed_count,
        _delta1072(x.quality.expectancy_net_r,y.quality.expectancy_net_r),
        _delta1072(x.quality.profit_factor,y.quality.profit_factor),
        _delta1072(x.distribution.win_rate,y.distribution.win_rate)) for x,y in zip(a,b))


from .synthetic_portfolio_metrics699 import HoldingDuration704


@dataclass(frozen=True)
class HoldingDelta1094:
    regime: Regime1019
    primary: HoldingDuration704
    reference: HoldingDuration704
    weighted_mean_seconds_delta: Fraction | None
    realized_share_delta: int


def holding1094(reports: Reports1090) -> tuple[HoldingDelta1094,...]:
    a,b = reports.primary.holding,reports.reference.holding
    if tuple(x.regime for x in a)!=tuple(Regime1019) or tuple(x.regime for x in b)!=tuple(Regime1019):
        raise ValueError("MST_1094_EXACT_HOLDING_LABELS")
    return tuple(HoldingDelta1094(x.regime,x.duration,y.duration,
        _delta1072(x.duration.weighted_mean_seconds,y.duration.weighted_mean_seconds),
        x.duration.realized_shares-y.duration.realized_shares) for x,y in zip(a,b))


@dataclass(frozen=True)
class RegimeCycleDelta1095:
    index: int
    regime: Regime1019
    primary_pnl: Fraction
    reference_pnl: Fraction
    return_delta: Fraction


def _cycle_keys1095(count: int) -> tuple[tuple[int,Regime1019],...]:
    if type(count) is not int or count<=0:
        raise ValueError("MST_1095_POSITIVE_CYCLE_COUNT")
    return tuple((i,r) for i in range(count) for r in Regime1019)


def contributions1095(reports: Reports1090, capital: Fraction, count: int) -> tuple[RegimeCycleDelta1095,...]:
    totals = pnl1092(reports,capital)
    a,b = reports.primary.contributions,reports.reference.contributions
    expected = _cycle_keys1095(count)
    if tuple((x.cycle_index,x.coverage.regime) for x in a)!=expected or tuple((x.cycle_index,x.coverage.regime) for x in b)!=expected:
        raise ValueError("MST_1095_EXACT_CYCLE_REGIME_KEYS")
    rows = tuple(RegimeCycleDelta1095(x.cycle_index,x.coverage.regime,x.realized_pnl,y.realized_pnl,
        (x.realized_pnl-y.realized_pnl)/capital) for x,y in zip(a,b))
    for total in totals:
        subset = tuple(x for x in rows if x.regime is total.regime)
        if sum(x.primary_pnl for x in subset)!=total.primary_pnl or sum(x.reference_pnl for x in subset)!=total.reference_pnl:
            raise ValueError("MST_1095_EXACT_REGIME_PNL_CONSERVATION")
    return rows


@dataclass(frozen=True)
class SensitivityDelta1096:
    omitted_cycle: int
    regime: Regime1019
    primary_remaining_lots: int
    reference_remaining_lots: int
    expectancy_delta: Fraction | None


def sensitivity1096(reports: Reports1090, count: int) -> tuple[SensitivityDelta1096,...]:
    _cycle_keys1095(count)
    expected = tuple((i,r) for r in Regime1019 for i in range(count))
    a,b = reports.primary.sensitivity,reports.reference.sensitivity
    if tuple((x.omitted_cycle,x.regime) for x in a)!=expected or tuple((x.omitted_cycle,x.regime) for x in b)!=expected:
        raise ValueError("MST_1096_EXACT_OMISSION_KEYS")
    return tuple(SensitivityDelta1096(x.omitted_cycle,x.regime,x.remaining_lots,y.remaining_lots,
        _delta1072(x.expectancy_net_r,y.expectancy_net_r)) for x,y in zip(a,b))


from .synthetic_experiment709 import BootstrapPolicy716, nominal_mean_interval716


@dataclass(frozen=True)
class RegimeInterval1097:
    regime: Regime1019
    cycle_count: int
    interval: tuple[Fraction,Fraction] | None
    independence_verified: bool = False


def intervals1097(rows: tuple[RegimeCycleDelta1095,...], count: int, policy: BootstrapPolicy716) -> tuple[RegimeInterval1097,...]:
    if type(policy) is not BootstrapPolicy716:
        raise ValueError("MST_1097_EXACT_POLICY")
    policy.__post_init__()
    if tuple((x.index,x.regime) for x in rows)!=_cycle_keys1095(count):
        raise ValueError("MST_1097_EXACT_CONTRIBUTION_KEYS")
    return tuple(RegimeInterval1097(r,count,nominal_mean_interval716(
        tuple(x.return_delta for x in rows if x.regime is r),policy)) for r in Regime1019)


from dataclasses import asdict
from .synthetic_manifest849 import _digest849
from .synthetic_multi_regime1019 import Observation1020
from .synthetic_multi_cycles1029 import cash1033


@dataclass(frozen=True)
class PairedRegimeReport1098:
    digest: str
    baseline_id: str
    observations: tuple[Observation1020,...]
    support: tuple[SupportDelta1091,...]
    pnl: tuple[RegimePnL1092,...]
    quality: tuple[RegimeQuality1093,...]
    holding: tuple[HoldingDelta1094,...]
    contributions: tuple[RegimeCycleDelta1095,...]
    sensitivity: tuple[SensitivityDelta1096,...]
    intervals: tuple[RegimeInterval1097,...]
    scope: str = "SYNTHETIC_MATCHED_ENTRY_REGIME_ONLY"
    sensitivity_is_confidence_interval: bool = False
    historical_performance_verified: bool = False
    market_regime_verified: bool = False
    decision: str = "NO_TRADE"


def report1098(pair: PairedRegime1089, policy: BootstrapPolicy716) -> PairedRegimeReport1098:
    reports = reports1090(pair)
    a,b = cash1033(pair.study.primary),cash1033(pair.study.reference)
    if a.initial_cash!=b.initial_cash:
        raise ValueError("MST_1098_COMMON_CAPITAL")
    count = len(pair.study.primary.cycles)
    pnl = pnl1092(reports,a.initial_cash)
    if sum(x.return_delta for x in pnl)!=(a.final_cash-b.final_cash)/a.initial_cash:
        raise ValueError("MST_1098_EXACT_RETURN_CONSERVATION")
    rows = contributions1095(reports,a.initial_cash,count)
    digest = _digest849({"pair":asdict(pair),"policy":asdict(policy)})
    return PairedRegimeReport1098(digest,pair.study.benchmark.baseline_id,reports.primary.evidence,
        support1091(reports),pnl,quality1093(reports),holding1094(reports),rows,
        sensitivity1096(reports,count),intervals1097(rows,count,policy))
