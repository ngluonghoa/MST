"""Synthetic settled-cycle entry-regime attribution; no market or trade authority."""
from dataclasses import dataclass, asdict
from fractions import Fraction

from .synthetic_multi_cycles1029 import Chain1032, cash1033, outcomes1034, rates1036
from .synthetic_multi_regime1019 import (Study1021, Observation1020, Regime1019, TaggedLot1023,
    Cohort1024, Coverage1025, Outcome1026, tagged1023, cohorts1024, _coverage1025, _outcome1026)
from .synthetic_constrained_metrics939 import _closed940, _holding943
from .synthetic_portfolio_metrics699 import HoldingDuration704
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class ChainRegime1039:
    chain: Chain1032
    studies: tuple[Study1021, ...]

    def __post_init__(self) -> None:
        if type(self.chain) is not Chain1032:
            raise ValueError("MST_1039_EXACT_CHAIN")
        self.chain.__post_init__()
        if type(self.studies) is not tuple or len(self.studies) != len(self.chain.cycles):
            raise ValueError("MST_1039_EXACT_STUDY_INVENTORY")
        for cycle, study in zip(self.chain.cycles, self.studies):
            if type(study) is not Study1021 or study.plan != cycle.plan:
                raise ValueError("MST_1039_EXACT_CYCLE_BINDING")
            study.__post_init__()
            if study.protocol != self.studies[0].protocol:
                raise ValueError("MST_1039_COMMON_FROZEN_PROTOCOL")


def evidence1040(study: ChainRegime1039) -> tuple[Observation1020, ...]:
    if type(study) is not ChainRegime1039:
        raise ValueError("MST_1040_EXACT_STUDY")
    study.__post_init__()
    observed: dict[str, Observation1020] = {}
    for cycle in study.studies:
        for row in cycle.observations:
            if row.evidence_id in observed and observed[row.evidence_id] != row:
                raise ValueError("MST_1040_IMMUTABLE_EVIDENCE")
            observed[row.evidence_id] = row
    return tuple(observed[k] for k in sorted(observed))


@dataclass(frozen=True)
class CycleTagged1041:
    cycle_index: int
    tagged: TaggedLot1023


def tagged1041(study: ChainRegime1039) -> tuple[CycleTagged1041, ...]:
    evidence1040(study)
    rows = tuple(CycleTagged1041(i, lot) for i, cycle in enumerate(study.studies)
                 for lot in tagged1023(cycle))
    if len({r.tagged.lot.key for r in rows}) != len(rows):
        raise ValueError("MST_1041_UNIQUE_CHAIN_LOTS")
    return rows


def _matrix1042(study: ChainRegime1039) -> tuple[tuple[Cohort1024, ...], ...]:
    evidence1040(study)
    matrix = tuple(cohorts1024(s) for s in study.studies)
    keys = tuple(lot.key for row in matrix for cohort in row for lot in cohort.lots)
    if len(set(keys)) != len(keys):
        raise ValueError("MST_1042_EXACT_CHAIN_PARTITION")
    return matrix


def _pool1042(matrix: tuple[tuple[Cohort1024, ...], ...]) -> tuple[Cohort1024, ...]:
    return tuple(Cohort1024(regime, tuple(l for row in matrix for l in row[i].lots),
                            tuple(a for row in matrix for a in row[i].allocations))
                 for i, regime in enumerate(Regime1019))


def cohorts1042(study: ChainRegime1039) -> tuple[Cohort1024, ...]:
    return _pool1042(_matrix1042(study))


@dataclass(frozen=True)
class Support1043:
    coverage: Coverage1025
    supporting_cycles: int


def _support1043(matrix: tuple[tuple[Cohort1024, ...], ...]) -> tuple[Support1043, ...]:
    return tuple(Support1043(_coverage1025(c), sum(bool(row[i].lots) for row in matrix))
                 for i, c in enumerate(_pool1042(matrix)))


def support1043(study: ChainRegime1039) -> tuple[Support1043, ...]:
    return _support1043(_matrix1042(study))


def outcomes1044(study: ChainRegime1039) -> tuple[Outcome1026, ...]:
    return tuple(_outcome1026(c) for c in cohorts1042(study))


@dataclass(frozen=True)
class Holding1045:
    regime: Regime1019
    duration: HoldingDuration704


def _holding1045(cohorts: tuple[Cohort1024, ...]) -> tuple[Holding1045, ...]:
    return tuple(Holding1045(c.regime, _holding943(c.lots, c.allocations)) for c in cohorts)


def holding1045(study: ChainRegime1039) -> tuple[Holding1045, ...]:
    return _holding1045(cohorts1042(study))


@dataclass(frozen=True)
class Contribution1046:
    cycle_index: int
    coverage: Coverage1025
    realized_pnl: Fraction


def _contributions1046(matrix: tuple[tuple[Cohort1024, ...], ...]) -> tuple[Contribution1046, ...]:
    return tuple(Contribution1046(i, _coverage1025(c),
                                  sum((a.net_pnl for a in c.allocations), Fraction(0)))
                 for i, row in enumerate(matrix) for c in row)


def contributions1046(study: ChainRegime1039) -> tuple[Contribution1046, ...]:
    return _contributions1046(_matrix1042(study))


@dataclass(frozen=True)
class Sensitivity1047:
    omitted_cycle: int
    regime: Regime1019
    remaining_lots: int
    expectancy_net_r: Fraction | None


def _sensitivity1047(matrix: tuple[tuple[Cohort1024, ...], ...]) -> tuple[Sensitivity1047, ...]:
    result = []
    for i, regime in enumerate(Regime1019):
        groups = tuple(_closed940(row[i].lots, row[i].allocations) for row in matrix)
        totals = tuple(sum((l.net_r for l in group), Fraction(0)) for group in groups)
        total = sum(totals, Fraction(0))
        count = sum(len(g) for g in groups)
        for k, (group, subtotal) in enumerate(zip(groups, totals)):
            n = count - len(group)
            result.append(Sensitivity1047(k, regime, n, (total-subtotal)/n if n else None))
    return tuple(result)


def sensitivity1047(study: ChainRegime1039) -> tuple[Sensitivity1047, ...]:
    return _sensitivity1047(_matrix1042(study))

@dataclass(frozen=True)
class Report1048:
    digest: str
    evidence: tuple[Observation1020, ...]
    support: tuple[Support1043, ...]
    outcomes: tuple[Outcome1026, ...]
    holding: tuple[Holding1045, ...]
    contributions: tuple[Contribution1046, ...]
    sensitivity: tuple[Sensitivity1047, ...]
    scope: str = "SYNTHETIC_SETTLED_CYCLE_ENTRY_REGIME"
    sensitivity_is_confidence_interval: bool = False
    historical_performance_verified: bool = False
    market_regime_verified: bool = False
    decision: str = "NO_TRADE"


def report1048(study: ChainRegime1039) -> Report1048:
    matrix = _matrix1042(study)
    pooled = _pool1042(matrix)
    support = _support1043(matrix)
    outcomes = tuple(_outcome1026(c) for c in pooled)
    holding = _holding1045(pooled)
    contributions = _contributions1046(matrix)
    cash, actual, rates = cash1033(study.chain), outcomes1034(study.chain), rates1036(study.chain)
    sums = (sum(r.distribution.wins for r in outcomes), sum(r.distribution.losses for r in outcomes), sum(r.distribution.flats for r in outcomes))
    expected = (actual.distribution.wins, actual.distribution.losses, actual.distribution.flats)
    if sums != expected or sum(r.realized_pnl for r in outcomes) != cash.final_cash-cash.initial_cash:
        raise ValueError("MST_1048_EXACT_OUTCOME_CONSERVATION")
    if sum(r.duration.realized_shares for r in holding) != rates.sell.executed_shares or any(r.duration.remaining_shares for r in holding):
        raise ValueError("MST_1048_EXACT_SETTLED_SHARE_CONSERVATION")
    return Report1048(_digest849({"study": asdict(study)}), evidence1040(study), support,
                      outcomes, holding, contributions, _sensitivity1047(matrix))
