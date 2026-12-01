"""§596 epistemic position candidate boundary; never account verification."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum

from .contracts import Strategy
from .private_multitf_readiness import BaselineResolvedInputs


class PositionState596(str,Enum):
    NOT_PROVIDED="NOT_PROVIDED"
    FLAT_CANDIDATE="FLAT_CANDIDATE"
    OPEN_CANDIDATE="OPEN_CANDIDATE"
    STALE="STALE"
    CONFLICTING="CONFLICTING"
    UNVERIFIED="UNVERIFIED"


@dataclass(frozen=True)
class PositionSnapshot596:
    instrument_id: str
    exchange: str
    strategy: Strategy
    source_id: str
    revision: str
    known_at_utc: datetime
    shares: int
    settled_shares: int
    protective_stop: Decimal|None
    stop_known_at_utc: datetime|None


@dataclass(frozen=True)
class PositionEvidence596:
    state: PositionState596
    reason: str
    private_snapshot: PositionSnapshot596|None = None

    @property
    def position_verified(self) -> bool:
        return False

    @property
    def sell_quantity(self) -> None:
        return None


def _utc596(t: object) -> bool:
    return type(t) is datetime and t.utcoffset()==timedelta(0)


def _decimal596(v: object) -> bool:
    return type(v) is Decimal and v.is_finite() and v>0


def _validate596(p: PositionSnapshot596) -> None:
    if type(p) is not PositionSnapshot596 or type(p.strategy) is not Strategy:
        raise ValueError("MST_596_EXACT_POSITION_SNAPSHOT")
    if any(type(v) is not str or not v.strip() for v in (p.instrument_id,p.exchange,p.source_id,p.revision)):
        raise ValueError("MST_596_EXPLICIT_POSITION_SCOPE")
    if not _utc596(p.known_at_utc):
        raise ValueError("MST_596_EXACT_POSITION_CLOCK")
    if type(p.shares) is not int or type(p.settled_shares) is not int or not 0<=p.settled_shares<=p.shares:
        raise ValueError("MST_596_NONNEGATIVE_POSITION_COUNTS")
    if (p.protective_stop is None)!=(p.stop_known_at_utc is None):
        raise ValueError("MST_596_COMPLETE_STOP_POLICY")
    if p.protective_stop is not None and (not _decimal596(p.protective_stop) or not _utc596(p.stop_known_at_utc)):
        raise ValueError("MST_596_EXPLICIT_STOP_PRICE_AND_CLOCK")


def resolve_position596(inputs: BaselineResolvedInputs, *,strategy: Strategy,
                        snapshots: tuple[PositionSnapshot596,...],max_age_seconds: int) -> PositionEvidence596:
    if type(inputs) is not BaselineResolvedInputs or type(strategy) is not Strategy:
        raise ValueError("MST_596_EXACT_INPUT_SCOPE")
    if type(snapshots) is not tuple or len(snapshots)>16 or type(max_age_seconds) is not int or not 0<=max_age_seconds<=86400:
        raise ValueError("MST_596_EXPLICIT_BOUNDED_POLICY")
    if not snapshots:
        return PositionEvidence596(PositionState596.NOT_PROVIDED,"NO_POSITION_DATA_PROVIDED")
    for p in snapshots:
        _validate596(p)
    if any((p.instrument_id,p.exchange,p.strategy)!=(inputs.instrument_id,inputs.exchange,strategy) for p in snapshots):
        return PositionEvidence596(PositionState596.CONFLICTING,"POSITION_SCOPE_MISMATCH")
    if len(set(snapshots))!=1:
        return PositionEvidence596(PositionState596.CONFLICTING,"POSITION_REVISION_OR_SOURCE_CONFLICT")
    p=snapshots[0]
    age=inputs.as_of_utc-p.known_at_utc
    if age<timedelta(0) or (p.stop_known_at_utc is not None and p.stop_known_at_utc>inputs.as_of_utc):
        return PositionEvidence596(PositionState596.UNVERIFIED,"POSITION_OR_STOP_NOT_YET_KNOWN")
    if age>timedelta(seconds=max_age_seconds):
        return PositionEvidence596(PositionState596.STALE,"EXPLICIT_POSITION_FRESHNESS_EXCEEDED")
    state=PositionState596.OPEN_CANDIDATE if p.shares else PositionState596.FLAT_CANDIDATE
    return PositionEvidence596(state,"HYPOTHETICAL_POSITION_ONLY",p)
