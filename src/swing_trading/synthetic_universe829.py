"""§829–838 synthetic point-in-time universe and regime evidence; no source/trade authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_portfolio669 import _encode678


def _id829(value: str) -> bool:
    return type(value) is str and bool(value.strip()) and len(value)<=256


@dataclass(frozen=True, order=True)
class Instrument829:
    instrument_id: str
    venue: str

    def __post_init__(self) -> None:
        if not _id829(self.instrument_id) or not _id829(self.venue):
            raise ValueError("MST_829_EXACT_INSTRUMENT_IDENTITY")

class Listing830(str, Enum):
    LISTED = "LISTED"
    SUSPENDED = "SUSPENDED"
    DELISTED = "DELISTED"
    NOT_LISTED = "NOT_LISTED"


@dataclass(frozen=True)
class ListingEvent830:
    instrument: Instrument829
    symbol: str
    state: Listing830
    effective_at: datetime
    known_at: datetime
    revision_id: str

    def __post_init__(self) -> None:
        if type(self.instrument) is not Instrument829 or type(self.state) is not Listing830:
            raise ValueError("MST_830_EXACT_LISTING_EVENT")
        self.instrument.__post_init__()
        require_utc(self.effective_at)
        require_utc(self.known_at)
        if not _id829(self.symbol) or not _id829(self.revision_id):
            raise ValueError("MST_830_EXACT_REVISION_AND_SYMBOL")

@dataclass(frozen=True)
class Universe831:
    instruments: tuple[Instrument829,...]
    events: tuple[ListingEvent830,...]
    inventory_id: str

    def __post_init__(self) -> None:
        if not _id829(self.inventory_id):
            raise ValueError("MST_831_EXACT_INVENTORY_ID")
        if type(self.instruments) is not tuple or not 1<=len(self.instruments)<=8192:
            raise ValueError("MST_831_BOUNDED_INSTRUMENT_INVENTORY")
        if any(type(i) is not Instrument829 for i in self.instruments):
            raise ValueError("MST_831_EXACT_INSTRUMENTS")
        if len(set(self.instruments))!=len(self.instruments):
            raise ValueError("MST_831_UNIQUE_INSTRUMENTS")
        _events831(self)


def _events831(universe: Universe831) -> None:
    if type(universe.events) is not tuple or len(universe.events)>131072:
        raise ValueError("MST_831_BOUNDED_EVENT_INVENTORY")
    instruments = set(universe.instruments)
    revisions: set[tuple[Instrument829,str]] = set()
    clocks: set[tuple[Instrument829,datetime,datetime]] = set()
    for e in universe.events:
        if type(e) is not ListingEvent830 or e.instrument not in instruments:
            raise ValueError("MST_831_EVENT_OUTSIDE_INVENTORY")
        e.__post_init__()
        revision = e.instrument,e.revision_id
        clock = e.instrument,e.effective_at,e.known_at
        if revision in revisions or clock in clocks:
            raise ValueError("MST_831_AMBIGUOUS_REVISION")
        revisions.add(revision)
        clocks.add(clock)

def visible_listings832(universe: Universe831, as_of: datetime) -> tuple[ListingEvent830,...]:
    require_utc(as_of)
    if type(universe) is not Universe831:
        raise ValueError("MST_832_EXACT_UNIVERSE")
    universe.__post_init__()
    latest: dict[Instrument829,ListingEvent830] = {}
    for e in universe.events:
        if e.effective_at<=as_of and e.known_at<=as_of:
            old = latest.get(e.instrument)
            if old is None or (e.effective_at,e.known_at)>(old.effective_at,old.known_at):
                latest[e.instrument] = e
    return tuple(latest[k] for k in sorted(latest))

@dataclass(frozen=True)
class Membership833:
    instrument: Instrument829
    listing: ListingEvent830 | None

    @property
    def listing_eligible(self) -> bool:
        return self.listing is not None and self.listing.state is Listing830.LISTED


def membership833(universe: Universe831, as_of: datetime) -> tuple[Membership833,...]:
    visible = visible_listings832(universe,as_of)
    lookup = {e.instrument:e for e in visible}
    listed_symbols = [(e.instrument.venue,e.symbol) for e in visible if e.state is Listing830.LISTED]
    if len(set(listed_symbols))!=len(listed_symbols):
        raise ValueError("MST_833_AMBIGUOUS_LIVE_SYMBOL")
    return tuple(Membership833(i,lookup.get(i)) for i in sorted(universe.instruments))

class Coverage834(str, Enum):
    COMPLETE = "COMPLETE"
    INCOMPLETE = "INCOMPLETE"
    NOT_REQUESTED = "NOT_REQUESTED"


@dataclass(frozen=True)
class CoverageWitness834:
    instrument: Instrument829
    cutoff: datetime
    known_at: datetime
    state: Coverage834
    snapshot_id: str

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        require_utc(self.known_at)
        if type(self.instrument) is not Instrument829 or type(self.state) is not Coverage834:
            raise ValueError("MST_834_EXACT_COVERAGE_WITNESS")
        self.instrument.__post_init__()
        if not _id829(self.snapshot_id) or self.known_at>self.cutoff:
            raise ValueError("MST_834_CAUSAL_SNAPSHOT")


@dataclass(frozen=True)
class Eligible834:
    membership: Membership833
    coverage: CoverageWitness834 | None

    @property
    def eligible(self) -> bool:
        return (self.membership.listing_eligible and self.coverage is not None
                and self.coverage.state is Coverage834.COMPLETE)


def coverage834(universe: Universe831, as_of: datetime,
                witnesses: tuple[CoverageWitness834,...]) -> tuple[Eligible834,...]:
    rows = membership833(universe,as_of)
    if type(witnesses) is not tuple or len(witnesses)>len(rows):
        raise ValueError("MST_834_EXACT_COVERAGE_INVENTORY")
    lookup: dict[Instrument829,CoverageWitness834] = {}
    for w in witnesses:
        if type(w) is not CoverageWitness834:
            raise ValueError("MST_834_EXACT_WITNESS")
        w.__post_init__()
        if w.instrument not in universe.instruments or w.instrument in lookup or w.cutoff!=as_of:
            raise ValueError("MST_834_COVERAGE_SCOPE")
        lookup[w.instrument] = w
    return tuple(Eligible834(r,lookup.get(r.instrument)) for r in rows)

class Regime835(str, Enum):
    BULL = "BULL"
    BEAR = "BEAR"
    RANGE = "RANGE"
    VOLATILE = "VOLATILE"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class RegimeWitness835:
    cutoff: datetime
    known_at: datetime
    regime: Regime835
    policy_version: str
    snapshot_id: str

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        require_utc(self.known_at)
        if type(self.regime) is not Regime835 or self.known_at>self.cutoff:
            raise ValueError("MST_835_CAUSAL_REGIME")
        if not _id829(self.policy_version) or not _id829(self.snapshot_id):
            raise ValueError("MST_835_EXACT_REGIME_EVIDENCE")

@dataclass(frozen=True)
class Outcome836:
    sample_id: str
    instrument: Instrument829
    decision_at: datetime
    known_at: datetime
    net_r: Fraction

    def __post_init__(self) -> None:
        require_utc(self.decision_at)
        require_utc(self.known_at)
        if type(self.instrument) is not Instrument829 or not _id829(self.sample_id):
            raise ValueError("MST_836_EXACT_OUTCOME_ID")
        self.instrument.__post_init__()
        if type(self.net_r) is not Fraction or self.known_at<=self.decision_at:
            raise ValueError("MST_836_CAUSAL_EXACT_OUTCOME")


@dataclass(frozen=True)
class Slice836:
    universe: Universe831
    cutoff: datetime
    witnesses: tuple[CoverageWitness834,...]
    regime: RegimeWitness835
    outcomes: tuple[Outcome836,...]
    report_as_of: datetime

    def __post_init__(self) -> None:
        require_utc(self.report_as_of)
        if type(self.regime) is not RegimeWitness835 or self.regime.cutoff!=self.cutoff:
            raise ValueError("MST_836_EXACT_REGIME_CUTOFF")
        self.regime.__post_init__()
        if self.report_as_of<self.cutoff:
            raise ValueError("MST_836_REPORT_BEFORE_CUTOFF")
        _outcomes836(self)


def _outcomes836(s: Slice836) -> None:
    eligible = {r.membership.instrument for r in coverage834(s.universe,s.cutoff,s.witnesses) if r.eligible}
    if type(s.outcomes) is not tuple or len(s.outcomes)>len(eligible):
        raise ValueError("MST_836_BOUNDED_OUTCOMES")
    seen: set[Instrument829] = set()
    ids: set[str] = set()
    for o in s.outcomes:
        if type(o) is not Outcome836:
            raise ValueError("MST_836_EXACT_OUTCOME")
        o.__post_init__()
        if o.instrument not in eligible or o.instrument in seen or o.sample_id in ids:
            raise ValueError("MST_836_EXACT_ELIGIBLE_UNIQUE_OUTCOME")
        if o.decision_at!=s.cutoff or o.known_at>s.report_as_of:
            raise ValueError("MST_836_CAUSAL_REPORT_OUTCOME")
        seen.add(o.instrument)
        ids.add(o.sample_id)

@dataclass(frozen=True)
class RegimeMetrics837:
    regime: Regime835
    requested: int
    eligible: int
    observed: int
    missing_outcomes: int
    mean_net_r: Fraction | None


def _slices837(slices: tuple[Slice836,...]) -> tuple[Slice836,...]:
    if type(slices) is not tuple or not 1<=len(slices)<=1024:
        raise ValueError("MST_837_BOUNDED_SLICES")
    if any(type(s) is not Slice836 for s in slices):
        raise ValueError("MST_837_EXACT_SLICES")
    for s in slices:
        s.__post_init__()
    if len({s.cutoff for s in slices})!=len(slices):
        raise ValueError("MST_837_UNIQUE_CUTOFFS")
    ids = tuple(o.sample_id for s in slices for o in s.outcomes)
    if len(set(ids))!=len(ids):
        raise ValueError("MST_837_GLOBAL_SAMPLE_IDENTITY")
    if len({s.regime.policy_version for s in slices})!=1:
        raise ValueError("MST_837_SAME_REGIME_POLICY")
    return tuple(sorted(slices,key=lambda s:s.cutoff))


def _regime837(slices: tuple[Slice836,...], regime: Regime835) -> RegimeMetrics837:
    group = tuple(s for s in slices if s.regime.regime is regime)
    requested = sum(len(s.universe.instruments) for s in group)
    eligible = sum(r.eligible for s in group for r in coverage834(s.universe,s.cutoff,s.witnesses))
    values = tuple(o.net_r for s in group for o in s.outcomes)
    return RegimeMetrics837(regime,requested,eligible,len(values),eligible-len(values),
                            sum(values,Fraction(0))/len(values) if values else None)


def regime_metrics837(slices: tuple[Slice836,...]) -> tuple[RegimeMetrics837,...]:
    ordered = _slices837(slices)
    return tuple(_regime837(ordered,r) for r in Regime835)

@dataclass(frozen=True)
class UniverseReport838:
    metrics: tuple[RegimeMetrics837,...]
    requested: int
    eligible: int
    observed: int
    evidence_digest: str
    scope: str = "SYNTHETIC_POINT_IN_TIME_UNIVERSE_ONLY"
    source_coverage_verified: bool = False
    decision: str = "NO_TRADE"


def _canonical838(s: Slice836) -> dict[str,object]:
    return {"inventory_id":s.universe.inventory_id,"cutoff":s.cutoff,
            "report_as_of":s.report_as_of,"regime":asdict(s.regime),
            "membership":[asdict(r) for r in coverage834(s.universe,s.cutoff,s.witnesses)],
            "outcomes":[asdict(o) for o in sorted(s.outcomes,key=lambda o:o.sample_id)]}


def universe_report838(slices: tuple[Slice836,...]) -> UniverseReport838:
    ordered = _slices837(slices)
    metrics = regime_metrics837(ordered)
    payload = tuple(_canonical838(s) for s in ordered)
    digest = sha256(json.dumps(payload,default=_encode678,sort_keys=True,
                              separators=(",",":")).encode("utf-8")).hexdigest()
    return UniverseReport838(metrics,sum(m.requested for m in metrics),
                             sum(m.eligible for m in metrics),sum(m.observed for m in metrics),digest)
