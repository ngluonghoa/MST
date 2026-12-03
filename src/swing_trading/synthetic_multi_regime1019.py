"""Synthetic entry-regime stratification; not a market classifier or historical authority."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from fractions import Fraction

from .replay import require_utc
from .synthetic_manifest849 import _id849, _hex849


class Regime1019(str, Enum):
    BULL = "BULL"
    BEAR = "BEAR"
    RANGE = "RANGE"
    VOLATILE = "VOLATILE"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class Protocol1019:
    revision: str
    definition_sha256: str
    frozen_utc: datetime
    synthetic_only: bool = True

    def __post_init__(self) -> None:
        require_utc(self.frozen_utc)
        if not _id849(self.revision) or not _hex849(self.definition_sha256,64):
            raise ValueError("MST_1019_FROZEN_REGIME_DEFINITION")
        if self.synthetic_only is not True:
            raise ValueError("MST_1019_SYNTHETIC_ONLY")

@dataclass(frozen=True)
class Observation1020:
    protocol_revision: str
    evidence_id: str
    start: datetime
    end: datetime
    known_utc: datetime
    regime: Regime1019

    def __post_init__(self) -> None:
        for at in (self.start,self.end,self.known_utc):
            require_utc(at)
        if not _id849(self.protocol_revision) or not _id849(self.evidence_id):
            raise ValueError("MST_1020_EXACT_REGIME_ID")
        if not self.known_utc <= self.start < self.end:
            raise ValueError("MST_1020_CAUSAL_VALIDITY")
        if type(self.regime) is not Regime1019 or self.regime is Regime1019.UNKNOWN:
            raise ValueError("MST_1020_EXPLICIT_CLASSIFICATION")

from .synthetic_multi_cash979 import MultiCash979, validate980


@dataclass(frozen=True)
class Study1021:
    plan: MultiCash979
    protocol: Protocol1019
    observations: tuple[Observation1020,...]

    def __post_init__(self) -> None:
        validate980(self.plan)
        if type(self.protocol) is not Protocol1019:
            raise ValueError("MST_1021_EXACT_PROTOCOL")
        self.protocol.__post_init__()
        if self.protocol.frozen_utc > self.plan.buys.plan.config.frozen_utc:
            raise ValueError("MST_1021_PRE_STUDY_FREEZE")
        if type(self.observations) is not tuple or len(self.observations)>4096:
            raise ValueError("MST_1021_BOUNDED_INVENTORY")
        for row in self.observations:
            self._observation(row)
        if len({r.evidence_id for r in self.observations}) != len(self.observations):
            raise ValueError("MST_1021_UNIQUE_EVIDENCE")
        if any(a.end>b.start for a,b in zip(self.observations,self.observations[1:])):
            raise ValueError("MST_1021_CANONICAL_NONOVERLAP")

    def _observation(self,row: Observation1020) -> None:
        if type(row) is not Observation1020:
            raise ValueError("MST_1021_EXACT_OBSERVATION")
        row.__post_init__()
        if row.protocol_revision != self.protocol.revision or row.known_utc < self.protocol.frozen_utc:
            raise ValueError("MST_1021_PROTOCOL_BINDING")
        if row.start > self.plan.buys.plan.cutoff or row.end <= self.plan.buys.plan.config.frozen_utc:
            raise ValueError("MST_1021_ORPHAN_INTERVAL")

@dataclass(frozen=True)
class RegimeAt1022:
    regime: Regime1019
    evidence_id: str | None


def _at1022(study: Study1021, at: datetime) -> RegimeAt1022:
    require_utc(at)
    if not study.plan.buys.plan.config.frozen_utc <= at <= study.plan.buys.plan.cutoff:
        raise ValueError("MST_1022_OUTSIDE_ACQUISITION_WINDOW")
    row = next((r for r in study.observations if r.start<=at<r.end and r.known_utc<=at),None)
    if row is None:
        return RegimeAt1022(Regime1019.UNKNOWN,None)
    return RegimeAt1022(row.regime,row.evidence_id)


def at1022(study: Study1021, at: datetime) -> RegimeAt1022:
    if type(study) is not Study1021:
        raise ValueError("MST_1022_EXACT_STUDY")
    study.__post_init__()
    return _at1022(study,at)

from .synthetic_shared_sale909 import Lot909
from .synthetic_multi_metrics1009 import outcomes1009


@dataclass(frozen=True)
class TaggedLot1023:
    lot: Lot909
    tag: RegimeAt1022


def tagged1023(study: Study1021) -> tuple[TaggedLot1023,...]:
    if type(study) is not Study1021:
        raise ValueError("MST_1023_EXACT_STUDY")
    study.__post_init__()
    return tuple(TaggedLot1023(lot,_at1022(study,lot.acquisition.known_utc))
                 for book in outcomes1009(study.plan) for lot in book.lots)

from .synthetic_constrained_metrics939 import AllocationOutcome939


@dataclass(frozen=True)
class Cohort1024:
    regime: Regime1019
    lots: tuple[Lot909,...]
    allocations: tuple[AllocationOutcome939,...]


def cohorts1024(study: Study1021) -> tuple[Cohort1024,...]:
    tags = tagged1023(study)
    outcomes = tuple(a for b in outcomes1009(study.plan) for a in b.allocations)
    keys = {t.lot.key:t.tag.regime for t in tags}
    if len(keys)!=len(tags) or any(a.lot_key not in keys for a in outcomes):
        raise ValueError("MST_1024_EXACT_LOT_PARTITION")
    return tuple(Cohort1024(regime,tuple(t.lot for t in tags if t.tag.regime is regime),
                           tuple(a for a in outcomes if keys[a.lot_key] is regime))
                 for regime in Regime1019)

from .synthetic_constrained_metrics939 import _closed940


@dataclass(frozen=True)
class Coverage1025:
    regime: Regime1019
    acquisition_lots: int
    acquired_shares: int
    closed_lots: int
    realized_shares: int
    remaining_shares: int


def _coverage1025(c: Cohort1024) -> Coverage1025:
    acquired = sum(l.acquisition.shares for l in c.lots)
    sold = sum(a.shares for a in c.allocations)
    return Coverage1025(c.regime,len(c.lots),acquired,len(_closed940(c.lots,c.allocations)),
                        sold,acquired-sold)


def coverage1025(study: Study1021) -> tuple[Coverage1025,...]:
    return tuple(_coverage1025(c) for c in cohorts1024(study))

from .synthetic_portfolio_metrics699 import OutcomeDistribution702, OutcomeQuality703
from .synthetic_constrained_metrics939 import _distribution941, _quality942


@dataclass(frozen=True)
class Outcome1026:
    regime: Regime1019
    realized_pnl: Fraction
    distribution: OutcomeDistribution702
    quality: OutcomeQuality703


def _outcome1026(c: Cohort1024) -> Outcome1026:
    closed = _closed940(c.lots,c.allocations)
    return Outcome1026(c.regime,sum((a.net_pnl for a in c.allocations),Fraction(0)),
                       _distribution941(closed),_quality942(closed))


def outcomes1026(study: Study1021) -> tuple[Outcome1026,...]:
    return tuple(_outcome1026(c) for c in cohorts1024(study))

from .synthetic_portfolio_metrics699 import HoldingDuration704, nominal_wilson708
from .synthetic_constrained_metrics939 import _holding943


@dataclass(frozen=True)
class CohortMetrics1027:
    coverage: Coverage1025
    outcomes: Outcome1026
    holding: HoldingDuration704
    nominal_win_interval: tuple[float,float] | None
    iid_assumed_not_verified: bool


def _metrics1027(c: Cohort1024, *, assume_iid: bool) -> CohortMetrics1027:
    outcomes = _outcome1026(c)
    d = outcomes.distribution
    return CohortMetrics1027(_coverage1025(c),outcomes,_holding943(c.lots,c.allocations),
        nominal_wilson708(d.wins,d.count,assume_iid=assume_iid),assume_iid)


def metrics1027(study: Study1021, *, assume_iid: bool) -> tuple[CohortMetrics1027,...]:
    return tuple(_metrics1027(c,assume_iid=assume_iid) for c in cohorts1024(study))

from dataclasses import asdict
from .synthetic_manifest849 import _digest849
from .synthetic_multi_metrics1009 import realized1010, distribution1012, holding1014


@dataclass(frozen=True)
class Report1028:
    digest: str
    cohorts: tuple[CohortMetrics1027,...]
    scope: str = "SYNTHETIC_FROZEN_ENTRY_REGIME_ONLY"
    decision: str = "NO_TRADE"
    market_regime_verified: bool = False
    historical_performance_verified: bool = False


def report1028(study: Study1021, *, assume_iid: bool) -> Report1028:
    rows = metrics1027(study,assume_iid=assume_iid)
    realized = realized1010(study.plan)
    distribution = distribution1012(study.plan)
    holding = holding1014(study.plan)
    actual = (sum(r.outcomes.realized_pnl for r in rows),
              sum(r.coverage.closed_lots for r in rows),sum(r.coverage.realized_shares for r in rows),
              sum(r.coverage.remaining_shares for r in rows))
    if actual != (realized.net_pnl,distribution.count,holding.realized_shares,holding.remaining_shares):
        raise ValueError("MST_1028_EXACT_GLOBAL_CONSERVATION")
    return Report1028(_digest849({"study":asdict(study),"assume_iid":assume_iid}),rows)
