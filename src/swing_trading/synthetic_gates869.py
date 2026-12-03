"""§869–878 synthetic BT registry and evidence gate preview; no authority elevation."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from hashlib import sha256
from fractions import Fraction

from .replay import require_utc
from .synthetic_manifest849 import Manifest854, _id849, _hex849, _digest849


class Case869(str, Enum):
    BT01 = "BT-01"
    BT02 = "BT-02"
    BT03 = "BT-03"
    BT04 = "BT-04"
    BT05 = "BT-05"
    BT06 = "BT-06"
    BT07 = "BT-07"
    BT08 = "BT-08"
    BT09 = "BT-09"
    BT10 = "BT-10"
    BT11 = "BT-11"
    BT12 = "BT-12"
    BT13 = "BT-13"
    BT14 = "BT-14"
    BT15 = "BT-15"
    BT16 = "BT-16"


_CASE_SCOPES869 = (
    "CAUSAL_CLOCK", "CAUSAL_PIVOT", "CACHE_PARITY", "POINT_IN_TIME_SOURCE",
    "MISSING_DATA", "EVENT_LABELS", "EXECUTABLE_FILL", "DATED_COST_AND_RISK",
    "STRATEGY_AND_CAPITAL", "TEMPORAL_ISOLATION", "PARAMETER_FREEZE",
    "REPRODUCIBILITY", "TIMEFRAME_ABLATION", "REAL_DATA_COVERAGE",
    "AFTER_COST_ROBUSTNESS", "HOLDOUT_FORWARD_RELEASE",
)


def scope869(case: Case869) -> str:
    if type(case) is not Case869:
        raise ValueError("MST_869_REGISTERED_CASE_REQUIRED")
    return _CASE_SCOPES869[tuple(Case869).index(case)]

def _bytes870(value: bytes) -> bool:
    return type(value) is bytes and 1 <= len(value) <= 1048576


@dataclass(frozen=True)
class Fixture870:
    case: Case869
    fixture_id: str
    input_bytes: bytes
    expected_bytes: bytes

    def __post_init__(self) -> None:
        scope869(self.case)
        if not _id849(self.fixture_id):
            raise ValueError("MST_870_EXACT_FIXTURE_ID")
        if not _bytes870(self.input_bytes) or not _bytes870(self.expected_bytes):
            raise ValueError("MST_870_IMMUTABLE_FIXTURE_BYTES")

    @property
    def key(self) -> tuple[str, str]:
        return self.case.value, self.fixture_id

    @property
    def digest(self) -> str:
        return _digest849((self.key, sha256(self.input_bytes).hexdigest(),
                           sha256(self.expected_bytes).hexdigest()))

@dataclass(frozen=True)
class FixturePlan871:
    manifest: Manifest854
    declared_at: datetime
    fixtures: tuple[Fixture870, ...]

    def __post_init__(self) -> None:
        require_utc(self.declared_at)
        if type(self.manifest) is not Manifest854:
            raise ValueError("MST_871_EXACT_MANIFEST")
        self.manifest.__post_init__()
        if self.declared_at > self.manifest.run.created_at:
            raise ValueError("MST_871_PLAN_BEFORE_RUN")
        self._inventory()

    def _inventory(self) -> None:
        if type(self.fixtures) is not tuple or not 1 <= len(self.fixtures) <= 4096:
            raise ValueError("MST_871_BOUNDED_FIXTURES")
        for f in self.fixtures:
            if type(f) is not Fixture870:
                raise ValueError("MST_871_TYPED_FIXTURE")
            f.__post_init__()
        keys = tuple(f.key for f in self.fixtures)
        if keys != tuple(sorted(set(keys))):
            raise ValueError("MST_871_CANONICAL_FIXTURE_KEYS")
        if sum(len(f.input_bytes)+len(f.expected_bytes) for f in self.fixtures) > 16777216:
            raise ValueError("MST_871_BOUNDED_TOTAL_BYTES")

    @property
    def digest(self) -> str:
        return _digest849((self.manifest.digest, self.declared_at, tuple(f.digest for f in self.fixtures)))

@dataclass(frozen=True)
class Observation872:
    fixture_digest: str
    manifest_digest: str
    code_sha: str
    actual_bytes: bytes
    audit_bytes: bytes
    observed_at: datetime

    def __post_init__(self) -> None:
        require_utc(self.observed_at)
        if not _hex849(self.fixture_digest, 64) or not _hex849(self.manifest_digest, 64):
            raise ValueError("MST_872_EXACT_FIXTURE_AND_MANIFEST")
        if not _hex849(self.code_sha, 40):
            raise ValueError("MST_872_EXACT_CODE_SHA")
        if not _bytes870(self.actual_bytes) or not _bytes870(self.audit_bytes):
            raise ValueError("MST_872_ACTUAL_AND_AUDIT_REQUIRED")

    @property
    def digest(self) -> str:
        return _digest849((self.fixture_digest, self.manifest_digest, self.code_sha,
                           sha256(self.actual_bytes).hexdigest(), sha256(self.audit_bytes).hexdigest(),
                           self.observed_at))

@dataclass(frozen=True)
class Registry873:
    plan: FixturePlan871
    observations: tuple[Observation872, ...]
    as_of: datetime

    def __post_init__(self) -> None:
        require_utc(self.as_of)
        if type(self.plan) is not FixturePlan871:
            raise ValueError("MST_873_EXACT_PLAN")
        self.plan.__post_init__()
        if self.as_of < self.plan.manifest.run.created_at:
            raise ValueError("MST_873_RUN_NOT_STARTED")
        self._observations()

    def _observations(self) -> None:
        if type(self.observations) is not tuple or len(self.observations) > len(self.plan.fixtures):
            raise ValueError("MST_873_BOUNDED_OBSERVATIONS")
        allowed = {f.digest for f in self.plan.fixtures}
        seen: set[str] = set()
        for o in self.observations:
            self._verify(o, allowed, seen)
        if sum(len(o.actual_bytes)+len(o.audit_bytes) for o in self.observations) > 16777216:
            raise ValueError("MST_873_BOUNDED_OBSERVED_BYTES")

    def _verify(self, o: Observation872, allowed: set[str], seen: set[str]) -> None:
        if type(o) is not Observation872:
            raise ValueError("MST_873_TYPED_OBSERVATION")
        o.__post_init__()
        if o.fixture_digest not in allowed or o.fixture_digest in seen:
            raise ValueError("MST_873_EXACT_UNIQUE_FIXTURE")
        if o.manifest_digest != self.plan.manifest.digest or o.code_sha != self.plan.manifest.run.code_sha:
            raise ValueError("MST_873_EXACT_CODE_MANIFEST")
        if not self.plan.manifest.run.created_at <= o.observed_at <= self.as_of:
            raise ValueError("MST_873_CAUSAL_OBSERVATION")
        seen.add(o.fixture_digest)

    @property
    def digest(self) -> str:
        return _digest849((self.plan.digest, tuple(sorted(o.digest for o in self.observations)), self.as_of))

class FixtureState874(str, Enum):
    UNPLANNED = "UNPLANNED"
    NOT_OBSERVED = "NOT_OBSERVED"
    PARTIAL = "PARTIAL"
    MISMATCH = "MISMATCH"
    MATCHED_BYTES = "MATCHED_BYTES"


@dataclass(frozen=True)
class CaseResult874:
    case: Case869
    planned: int
    matched: int
    mismatched: int
    missing: int
    state: FixtureState874


def _state874(planned: int, matched: int, mismatched: int) -> FixtureState874:
    if not planned:
        return FixtureState874.UNPLANNED
    if mismatched:
        return FixtureState874.MISMATCH
    if not matched:
        return FixtureState874.NOT_OBSERVED
    if matched != planned:
        return FixtureState874.PARTIAL
    return FixtureState874.MATCHED_BYTES


def _case874(case: Case869, fixtures: tuple[Fixture870, ...],
             observations: dict[str, Observation872]) -> CaseResult874:
    scoped = tuple(f for f in fixtures if f.case is case)
    observed = tuple(f for f in scoped if f.digest in observations)
    matched = sum(observations[f.digest].actual_bytes == f.expected_bytes for f in observed)
    failed = len(observed)-matched
    return CaseResult874(case, len(scoped), matched, failed, len(scoped)-len(observed),
                         _state874(len(scoped), matched, failed))


def cases874(registry: Registry873) -> tuple[CaseResult874, ...]:
    if type(registry) is not Registry873:
        raise ValueError("MST_874_EXACT_REGISTRY")
    registry.__post_init__()
    observations = {o.fixture_digest: o for o in registry.observations}
    return tuple(_case874(c, registry.plan.fixtures, observations) for c in Case869)

from .synthetic_manifest849 import Output857, Reproduction858, reproduce858


@dataclass(frozen=True)
class Reproduction875:
    registry: Registry873
    original: Output857
    repeated: Output857

    def __post_init__(self) -> None:
        if type(self.registry) is not Registry873:
            raise ValueError("MST_875_EXACT_REGISTRY")
        self.registry.__post_init__()
        self._output(self.original)
        self._output(self.repeated)
        reproduce858(self.original, self.repeated)

    def _output(self, output: Output857) -> None:
        if type(output) is not Output857:
            raise ValueError("MST_875_EXACT_OUTPUT")
        output.__post_init__()
        if output.inputs.manifest.digest != self.registry.plan.manifest.digest:
            raise ValueError("MST_875_FOREIGN_MANIFEST")
        if output.completed_at > self.registry.as_of:
            raise ValueError("MST_875_FUTURE_OUTPUT")

    @property
    def result(self) -> Reproduction858:
        return reproduce858(self.original, self.repeated)

from .synthetic_forward859 import Inventory865, Outcome867, ForwardReport868, forward_report868


@dataclass(frozen=True)
class ForwardLink876:
    registry: Registry873
    inventory: Inventory865
    outcomes: tuple[Outcome867, ...]

    def __post_init__(self) -> None:
        if type(self.registry) is not Registry873 or type(self.inventory) is not Inventory865:
            raise ValueError("MST_876_EXACT_REGISTRY_FORWARD")
        self.registry.__post_init__()
        self.inventory.__post_init__()
        self._scope()
        forward_report868(self.inventory, self.outcomes)

    def _scope(self) -> None:
        plan = self.inventory.schedule.plan
        protocol = self.registry.plan.manifest.protocol
        if plan.holdout.verified.matrix.family.selection.plan != protocol.split:
            raise ValueError("MST_876_EXACT_TEMPORAL_SPLIT")
        if plan.baseline_id not in protocol.benchmarks:
            raise ValueError("MST_876_PREDECLARED_COMPARATOR")
        if self.inventory.as_of > self.registry.as_of:
            raise ValueError("MST_876_FUTURE_FORWARD_EVIDENCE")

    @property
    def result(self) -> ForwardReport868:
        return forward_report868(self.inventory, self.outcomes)

@dataclass(frozen=True)
class EvidenceAxes877:
    fixture_cases_matched: int
    fixture_cases_mismatched: int
    fixture_cases_incomplete: int
    artifact_reproduction_identical: bool
    holdout_mean: Fraction
    jointly_alerted: int
    matched_outcomes: int
    paired_net_r_delta: Fraction | None
    scan_count: int
    usable_scan_count: int
    missing_deliveries: int
    duplicate_delivery_attempts: int


def _linked877(reproduction: Reproduction875, forward: ForwardLink876) -> None:
    if type(reproduction) is not Reproduction875 or type(forward) is not ForwardLink876:
        raise ValueError("MST_877_TYPED_EVIDENCE_LINKS")
    reproduction.__post_init__()
    forward.__post_init__()
    if reproduction.registry != forward.registry:
        raise ValueError("MST_877_ONE_EXACT_REGISTRY")


def axes877(reproduction: Reproduction875, forward: ForwardLink876) -> EvidenceAxes877:
    _linked877(reproduction, forward)
    rows = cases874(reproduction.registry)
    matched = sum(r.state is FixtureState874.MATCHED_BYTES for r in rows)
    mismatched = sum(r.state is FixtureState874.MISMATCH for r in rows)
    result = forward.result
    op, p = result.operational, result.paired
    return EvidenceAxes877(matched, mismatched, len(rows)-matched-mismatched,
                           reproduction.result.identical_artifacts, result.holdout_mean,
                           p.jointly_alerted, p.matched_settled, p.mean_delta, op.requested,
                           dict(op.quality_counts)["READY"], op.missing_deliveries, op.retries)

class Stage878(str, Enum):
    ENGINE_FIXTURE_TESTED = "ENGINE_FIXTURE_TESTED"
    SOURCE_VERIFIED = "SOURCE_VERIFIED"
    HISTORICAL_BACKTEST_RUN = "HISTORICAL_BACKTEST_RUN"
    VALIDATION_PASS_OR_FAIL = "VALIDATION_PASS_OR_FAIL"
    OOS_PASS_OR_FAIL = "OOS_PASS_OR_FAIL"
    FORWARD_PASS_OR_FAIL = "FORWARD_PASS_OR_FAIL"
    RELEASE_APPROVED = "RELEASE_APPROVED"


_STAGE_BLOCKERS878 = (
    "INDEPENDENT_FIXTURE_EXECUTION_NOT_ATTESTED",
    "LICENSED_SOURCE_NOT_VERIFIED",
    "REAL_HISTORICAL_BACKTEST_NOT_RUN",
    "REAL_VALIDATION_NOT_RUN",
    "REAL_OOS_NOT_RUN",
    "REAL_FORWARD_NOT_RUN",
    "INDEPENDENT_RELEASE_APPROVAL_ABSENT",
)


@dataclass(frozen=True)
class GateReport878:
    evidence_digest: str
    axes: EvidenceAxes877

    @property
    def blocked_stages(self) -> tuple[tuple[str, str], ...]:
        return tuple((stage.value, reason) for stage, reason in zip(Stage878, _STAGE_BLOCKERS878))

    @property
    def release_approved(self) -> bool:
        return False

    @property
    def historical_backtest_run(self) -> bool:
        return False

    @property
    def decision(self) -> str:
        return "NO_TRADE"


def gates878(reproduction: Reproduction875, forward: ForwardLink876) -> GateReport878:
    axes = axes877(reproduction, forward)
    r, f = reproduction.result, forward.result
    digest = _digest849((reproduction.registry.digest, r.original_digest, r.repeated_digest,
                         f.holdout_digest, f.forward_digest, tuple(s.value for s in Stage878),
                         _STAGE_BLOCKERS878))
    return GateReport878(digest, axes)
