"""§859–868 synthetic forward/paper evidence; no live, release or trade authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from enum import Enum
from fractions import Fraction

from .replay import require_utc
from .synthetic_selection819 import Holdout827, holdout_result828, _digest819


def _key859(value: str) -> bool:
    return type(value) is str and 0 < len(value) <= 256 and value == value.strip()


def _hash859(value: str) -> bool:
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


@dataclass(frozen=True)
class ForwardPlan859:
    holdout: Holdout827
    baseline_id: str
    baseline_declared_at: datetime
    declared_at: datetime
    start: datetime
    stop: datetime

    def __post_init__(self) -> None:
        if type(self.holdout) is not Holdout827:
            raise ValueError("MST_859_EXACT_HOLDOUT")
        self.holdout.__post_init__()
        self._times()
        self._baseline()

    def _times(self) -> None:
        for at in (self.baseline_declared_at, self.declared_at, self.start, self.stop):
            require_utc(at)
        plan = self.holdout.verified.matrix.family.selection.plan
        if not self.baseline_declared_at <= plan.holdout.start:
            raise ValueError("MST_859_BASELINE_PRE_HOLDOUT")
        if not max(plan.holdout.stop, self.holdout.as_of) <= self.declared_at <= self.start < self.stop:
            raise ValueError("MST_859_DISJOINT_FORWARD")

    def _baseline(self) -> None:
        family = self.holdout.verified.matrix.family
        if not _key859(self.baseline_id) or self.baseline_id == self.holdout.verified.selected.candidate_id:
            raise ValueError("MST_859_DISTINCT_BASELINE")
        if self.baseline_id not in {c.candidate_id for c in family.candidates}:
            raise ValueError("MST_859_BASELINE_IN_FROZEN_FAMILY")

    @property
    def baseline_digest(self) -> str:
        return next(c.digest for c in self.holdout.verified.matrix.family.candidates
                    if c.candidate_id == self.baseline_id)

    @property
    def digest(self) -> str:
        return _digest819((holdout_result828(self.holdout).evidence_digest, self.baseline_digest,
                           self.baseline_declared_at, self.declared_at, self.start, self.stop))

@dataclass(frozen=True)
class Scan860:
    scan_id: str
    instrument: str
    scheduled_at: datetime

    def __post_init__(self) -> None:
        require_utc(self.scheduled_at)
        if not _key859(self.scan_id) or not _key859(self.instrument):
            raise ValueError("MST_860_EXACT_SCAN_ID")


@dataclass(frozen=True)
class Schedule860:
    plan: ForwardPlan859
    scans: tuple[Scan860, ...]

    def __post_init__(self) -> None:
        if type(self.plan) is not ForwardPlan859:
            raise ValueError("MST_860_EXACT_PLAN")
        self.plan.__post_init__()
        if type(self.scans) is not tuple or not 1 <= len(self.scans) <= 4096:
            raise ValueError("MST_860_BOUNDED_SCHEDULE")
        for scan in self.scans:
            self._validate_scan(scan)
        self._unique()

    def _validate_scan(self, scan: Scan860) -> None:
        if type(scan) is not Scan860:
            raise ValueError("MST_860_EXACT_SCAN")
        scan.__post_init__()
        if not self.plan.start <= scan.scheduled_at < self.plan.stop:
            raise ValueError("MST_860_SCAN_IN_FORWARD")

    def _unique(self) -> None:
        ids = tuple(s.scan_id for s in self.scans)
        if ids != tuple(sorted(set(ids))):
            raise ValueError("MST_860_CANONICAL_SCAN_IDS")
        if len({(s.instrument, s.scheduled_at) for s in self.scans}) != len(ids):
            raise ValueError("MST_860_DUPLICATE_OPPORTUNITY")

    @property
    def digest(self) -> str:
        return _digest819((self.plan.digest, tuple(asdict(s) for s in self.scans)))

class State861(str, Enum):
    READY = "READY"
    MISSING = "MISSING"
    STALE = "STALE"
    ERROR = "ERROR"


@dataclass(frozen=True)
class Quality861:
    scan: Scan860
    state: State861
    known_at: datetime
    source_digest: str | None

    def __post_init__(self) -> None:
        require_utc(self.known_at)
        if type(self.scan) is not Scan860 or type(self.state) is not State861:
            raise ValueError("MST_861_EXACT_QUALITY")
        self.scan.__post_init__()
        if self.known_at < self.scan.scheduled_at:
            raise ValueError("MST_861_CAUSAL_QUALITY")
        if self.state is State861.READY:
            if self.source_digest is None or not _hash859(self.source_digest):
                raise ValueError("MST_861_READY_SNAPSHOT_REQUIRED")
        elif self.source_digest is not None:
            raise ValueError("MST_861_NONREADY_NO_USABLE_SOURCE")

class Role862(str, Enum):
    CANDIDATE = "CANDIDATE"
    SHADOW = "SHADOW"


class Decision862(str, Enum):
    ALERT = "ALERT"
    NO_ALERT = "NO_ALERT"
    NOT_EVALUATED = "NOT_EVALUATED"


@dataclass(frozen=True)
class Observation862:
    quality: Quality861
    role: Role862
    model_digest: str
    decision: Decision862
    completed_at: datetime

    def __post_init__(self) -> None:
        require_utc(self.completed_at)
        if type(self.quality) is not Quality861:
            raise ValueError("MST_862_EXACT_QUALITY")
        self.quality.__post_init__()
        if type(self.role) is not Role862 or type(self.decision) is not Decision862 or not _hash859(self.model_digest):
            raise ValueError("MST_862_EXACT_OBSERVATION")
        if self.completed_at < self.quality.known_at:
            raise ValueError("MST_862_CAUSAL_COMPLETION")
        if (self.quality.state is State861.READY) == (self.decision is Decision862.NOT_EVALUATED):
            raise ValueError("MST_862_NO_ALERT_ON_UNUSABLE_SOURCE")

    @property
    def digest(self) -> str:
        return _digest819(asdict(self))

@dataclass(frozen=True)
class Pair863:
    schedule: Schedule860
    candidate: Observation862
    shadow: Observation862

    def __post_init__(self) -> None:
        if type(self.schedule) is not Schedule860:
            raise ValueError("MST_863_EXACT_SCHEDULE")
        self.schedule.__post_init__()
        p = self.schedule.plan
        self._leg(self.candidate, Role862.CANDIDATE, p.holdout.frozen.selected_digest)
        self._leg(self.shadow, Role862.SHADOW, p.baseline_digest)
        if self.candidate.quality != self.shadow.quality:
            raise ValueError("MST_863_SHARED_QUALITY")

    def _leg(self, observation: Observation862, role: Role862, digest: str) -> None:
        if type(observation) is not Observation862:
            raise ValueError("MST_863_EXACT_LEG")
        observation.__post_init__()
        if observation.role is not role or observation.model_digest != digest:
            raise ValueError("MST_863_FROZEN_MODEL_ROLE")
        if observation.quality.scan not in self.schedule.scans:
            raise ValueError("MST_863_SCHEDULED_SCAN_REQUIRED")
        if observation.completed_at >= self.schedule.plan.stop:
            raise ValueError("MST_863_COMPLETION_IN_FORWARD")

    @property
    def scan_id(self) -> str:
        return self.candidate.quality.scan.scan_id

    @property
    def digest(self) -> str:
        return _digest819((self.schedule.digest, self.candidate.digest, self.shadow.digest))

@dataclass(frozen=True)
class Delivery864:
    schedule_digest: str
    observation: Observation862
    delivered_at: datetime

    def __post_init__(self) -> None:
        require_utc(self.delivered_at)
        if not _hash859(self.schedule_digest) or type(self.observation) is not Observation862:
            raise ValueError("MST_864_EXACT_DELIVERY")
        self.observation.__post_init__()
        if self.observation.decision is not Decision862.ALERT:
            raise ValueError("MST_864_ALERT_REQUIRED")
        if self.delivered_at < self.observation.completed_at:
            raise ValueError("MST_864_CAUSAL_DELIVERY")

    @property
    def key(self) -> str:
        o = self.observation
        return _digest819((self.schedule_digest, o.quality.scan.scan_id, o.role.value, o.model_digest))


@dataclass(frozen=True)
class DeliveryAudit864:
    keys: tuple[str, ...]
    retry_count: int


def dedup864(deliveries: tuple[Delivery864, ...]) -> DeliveryAudit864:
    if type(deliveries) is not tuple or len(deliveries) > 32768:
        raise ValueError("MST_864_BOUNDED_DELIVERIES")
    seen: dict[str, str] = {}
    for d in deliveries:
        if type(d) is not Delivery864:
            raise ValueError("MST_864_TYPED_DELIVERY")
        d.__post_init__()
        prior = seen.setdefault(d.key, d.observation.digest)
        if prior != d.observation.digest:
            raise ValueError("MST_864_CONFLICTING_REPLAY")
    return DeliveryAudit864(tuple(sorted(seen)), len(deliveries)-len(seen))

@dataclass(frozen=True)
class Inventory865:
    schedule: Schedule860
    pairs: tuple[Pair863, ...]
    deliveries: tuple[Delivery864, ...]
    as_of: datetime

    def __post_init__(self) -> None:
        require_utc(self.as_of)
        if type(self.schedule) is not Schedule860:
            raise ValueError("MST_865_EXACT_SCHEDULE")
        self.schedule.__post_init__()
        if self.as_of < self.schedule.plan.stop:
            raise ValueError("MST_865_FORWARD_NOT_CLOSED")
        self._pairs()
        self._deliveries()

    def _pairs(self) -> None:
        if type(self.pairs) is not tuple or len(self.pairs) != len(self.schedule.scans):
            raise ValueError("MST_865_COMPLETE_PAIR_INVENTORY")
        for pair in self.pairs:
            if type(pair) is not Pair863 or pair.schedule != self.schedule:
                raise ValueError("MST_865_EXACT_PAIR_SCOPE")
            pair.__post_init__()
        if tuple(p.scan_id for p in self.pairs) != tuple(s.scan_id for s in self.schedule.scans):
            raise ValueError("MST_865_EXACT_CANONICAL_SCAN_INVENTORY")

    def _deliveries(self) -> None:
        dedup864(self.deliveries)
        allowed = {o.digest for p in self.pairs for o in (p.candidate, p.shadow)
                   if o.decision is Decision862.ALERT}
        for d in self.deliveries:
            if d.schedule_digest != self.schedule.digest or d.observation.digest not in allowed:
                raise ValueError("MST_865_FOREIGN_DELIVERY")
            if d.delivered_at > self.as_of:
                raise ValueError("MST_865_FUTURE_DELIVERY")

@dataclass(frozen=True)
class Operational866:
    requested: int
    quality_counts: tuple[tuple[str, int], ...]
    candidate_alerts: int
    shadow_alerts: int
    expected_deliveries: int
    delivered: int
    missing_deliveries: int
    retries: int
    candidate_mean_ready_latency_us: Fraction | None
    shadow_mean_ready_latency_us: Fraction | None


def _latency866(observations: tuple[Observation862, ...]) -> Fraction | None:
    elapsed = tuple(o.completed_at-o.quality.scan.scheduled_at for o in observations
                    if o.quality.state is State861.READY)
    if not elapsed:
        return None
    micros = sum((d.days*86400+d.seconds)*1000000+d.microseconds for d in elapsed)
    return Fraction(micros, len(elapsed))


def operational866(inventory: Inventory865) -> Operational866:
    if type(inventory) is not Inventory865:
        raise ValueError("MST_866_EXACT_INVENTORY")
    inventory.__post_init__()
    candidate = tuple(p.candidate for p in inventory.pairs)
    shadow = tuple(p.shadow for p in inventory.pairs)
    counts = tuple((s.value, sum(o.quality.state is s for o in candidate)) for s in State861)
    ca = sum(o.decision is Decision862.ALERT for o in candidate)
    sa = sum(o.decision is Decision862.ALERT for o in shadow)
    audit = dedup864(inventory.deliveries)
    delivered = len(audit.keys)
    return Operational866(len(candidate), counts, ca, sa, ca+sa, delivered, ca+sa-delivered,
                          audit.retry_count, _latency866(candidate), _latency866(shadow))

@dataclass(frozen=True)
class Outcome867:
    observation_digest: str
    net_r: Fraction
    known_at: datetime

    def __post_init__(self) -> None:
        require_utc(self.known_at)
        if not _hash859(self.observation_digest) or type(self.net_r) is not Fraction:
            raise ValueError("MST_867_EXACT_OUTCOME")


@dataclass(frozen=True)
class Paired867:
    jointly_alerted: int
    matched_settled: int
    missing_pairs: int
    candidate_mean: Fraction | None
    shadow_mean: Fraction | None
    mean_delta: Fraction | None


def _outcomes867(inventory: Inventory865, outcomes: tuple[Outcome867, ...]) -> dict[str, Fraction]:
    if type(outcomes) is not tuple or len(outcomes) > 8192:
        raise ValueError("MST_867_BOUNDED_OUTCOMES")
    allowed = {o.digest: o for p in inventory.pairs for o in (p.candidate, p.shadow)
               if o.decision is Decision862.ALERT}
    result: dict[str, Fraction] = {}
    for outcome in outcomes:
        _outcome867(outcome, allowed, inventory.as_of, result)
    return result


def _outcome867(outcome: Outcome867, allowed: dict[str, Observation862], as_of: datetime,
                result: dict[str, Fraction]) -> None:
    if type(outcome) is not Outcome867:
        raise ValueError("MST_867_TYPED_OUTCOME")
    outcome.__post_init__()
    key = outcome.observation_digest
    if key not in allowed or key in result:
        raise ValueError("MST_867_UNIQUE_ALERT_OUTCOME")
    if not allowed[key].completed_at <= outcome.known_at <= as_of:
        raise ValueError("MST_867_CAUSAL_OUTCOME")
    result[key] = outcome.net_r


def performance867(inventory: Inventory865, outcomes: tuple[Outcome867, ...]) -> Paired867:
    if type(inventory) is not Inventory865:
        raise ValueError("MST_867_EXACT_INVENTORY")
    inventory.__post_init__()
    values = _outcomes867(inventory, outcomes)
    jointly = tuple(p for p in inventory.pairs if p.candidate.decision is Decision862.ALERT
                    and p.shadow.decision is Decision862.ALERT)
    matched = tuple((values[p.candidate.digest], values[p.shadow.digest]) for p in jointly
                    if p.candidate.digest in values and p.shadow.digest in values)
    n = len(matched)
    if not n:
        return Paired867(len(jointly), 0, len(jointly), None, None, None)
    a = sum((x for x, _ in matched), Fraction(0))/n
    b = sum((y for _, y in matched), Fraction(0))/n
    return Paired867(len(jointly), n, len(jointly)-n, a, b, a-b)

@dataclass(frozen=True)
class ForwardReport868:
    holdout_digest: str
    forward_digest: str
    holdout_mean: Fraction
    operational: Operational866
    paired: Paired867
    observed_mean_change: Fraction | None
    scope: str = "SYNTHETIC_HOLDOUT_FORWARD_COMPARISON_ONLY"
    historical_backtest_run: bool = False
    forward_pass: bool = False
    release_approved: bool = False
    decision: str = "NO_TRADE"


def _evidence868(inventory: Inventory865, outcomes: tuple[Outcome867, ...]) -> str:
    deliveries = tuple(sorted((d.key, d.observation.digest, d.delivered_at) for d in inventory.deliveries))
    values = tuple(asdict(o) for o in sorted(outcomes, key=lambda o: o.observation_digest))
    return _digest819((inventory.schedule.digest, tuple(p.digest for p in inventory.pairs),
                       deliveries, values, inventory.as_of))


def forward_report868(inventory: Inventory865, outcomes: tuple[Outcome867, ...]) -> ForwardReport868:
    operational = operational866(inventory)
    paired = performance867(inventory, outcomes)
    holdout = holdout_result828(inventory.schedule.plan.holdout)
    mean = holdout.holdout.mean_net_r
    change = None if paired.candidate_mean is None else paired.candidate_mean-mean
    return ForwardReport868(holdout.evidence_digest, _evidence868(inventory, outcomes), mean,
                            operational, paired, change)
