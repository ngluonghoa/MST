"""§849–858 reproducible synthetic experiment envelope; no historical or release authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_portfolio669 import _encode678


def _id849(value: str) -> bool:
    return type(value) is str and bool(value.strip()) and len(value)<=256


def _hex849(value: str, size: int) -> bool:
    return type(value) is str and len(value)==size and all(c in "0123456789abcdef" for c in value)


def _digest849(value: object) -> str:
    return sha256(json.dumps(value,default=_encode678,sort_keys=True,
                             separators=(",",":")).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Run849:
    experiment_id: str
    run_id: str
    code_sha: str
    created_at: datetime

    def __post_init__(self) -> None:
        require_utc(self.created_at)
        if not _id849(self.experiment_id) or not _id849(self.run_id):
            raise ValueError("MST_849_EXACT_RUN_ID")
        if not _hex849(self.code_sha,40):
            raise ValueError("MST_849_EXACT_CODE_SHA")

@dataclass(frozen=True)
class Versions850:
    detector: str
    rule: str
    variant: str
    parameters: str
    features: str
    calendar: str
    label: str
    fill: str
    slippage: str
    fee: str
    tax: str
    settlement: str
    revision_policy: str

    def __post_init__(self) -> None:
        if not all(_id849(v) for v in asdict(self).values()):
            raise ValueError("MST_850_EXPLICIT_COMPONENT_VERSIONS")
        if self.revision_policy!="AS_KNOWN_AT_DECISION":
            raise ValueError("MST_850_CAUSAL_REVISION_POLICY")

@dataclass(frozen=True)
class Dataset851:
    provider_id: str
    dataset_id: str
    dataset_digest: str
    coverage_start: datetime
    coverage_stop: datetime
    source_rights_verified: bool = False
    synthetic_only: bool = True

    def __post_init__(self) -> None:
        require_utc(self.coverage_start)
        require_utc(self.coverage_stop)
        if not _id849(self.provider_id) or not _id849(self.dataset_id):
            raise ValueError("MST_851_EXACT_DATASET_ID")
        if not _hex849(self.dataset_digest,64) or self.coverage_start>=self.coverage_stop:
            raise ValueError("MST_851_EXACT_COVERAGE_AND_HASH")
        if self.source_rights_verified is not False or self.synthetic_only is not True:
            raise ValueError("MST_851_NO_EXTERNAL_SOURCE_AUTHORITY")

from .synthetic_universe829 import Instrument829


@dataclass(frozen=True)
class Study852:
    start: datetime
    stop: datetime
    timezone_id: str
    universe: tuple[Instrument829,...]
    exclusions: tuple[tuple[Instrument829,str],...]

    def __post_init__(self) -> None:
        require_utc(self.start)
        require_utc(self.stop)
        if self.start>=self.stop or self.timezone_id!="Asia/Ho_Chi_Minh":
            raise ValueError("MST_852_EXACT_STUDY_WINDOW")
        _universe852(self)
        _exclusions852(self)


def _universe852(s: Study852) -> None:
    if type(s.universe) is not tuple or not 1<=len(s.universe)<=8192:
        raise ValueError("MST_852_BOUNDED_UNIVERSE")
    for i in s.universe:
        if type(i) is not Instrument829:
            raise ValueError("MST_852_EXACT_INSTRUMENT")
        i.__post_init__()
    if s.universe!=tuple(sorted(set(s.universe))):
        raise ValueError("MST_852_CANONICAL_UNIVERSE")


def _exclusions852(s: Study852) -> None:
    if type(s.exclusions) is not tuple or len(s.exclusions)>=len(s.universe):
        raise ValueError("MST_852_EXACT_EXCLUSION_INVENTORY")
    seen: set[Instrument829] = set()
    for i,reason in s.exclusions:
        if i not in s.universe or i in seen or not _id849(reason):
            raise ValueError("MST_852_EXPLICIT_UNIQUE_EXCLUSION")
        seen.add(i)
    if tuple(i for i,_ in s.exclusions)!=tuple(sorted(seen)):
        raise ValueError("MST_852_CANONICAL_EXCLUSIONS")

from .synthetic_temporal809 import TemporalPlan810


@dataclass(frozen=True)
class Protocol853:
    split: TemporalPlan810
    benchmarks: tuple[str,...]
    seed: int
    label_horizon_seconds: int
    limitations: tuple[str,...]

    def __post_init__(self) -> None:
        if type(self.split) is not TemporalPlan810:
            raise ValueError("MST_853_EXACT_SPLIT")
        self.split.__post_init__()
        if type(self.seed) is not int or not 0<=self.seed<2**64:
            raise ValueError("MST_853_EXPLICIT_SEED")
        if type(self.label_horizon_seconds) is not int or not 1<=self.label_horizon_seconds<=31622400:
            raise ValueError("MST_853_EXPLICIT_LABEL_HORIZON")
        _strings853(self.benchmarks)
        _strings853(self.limitations)


def _strings853(values: tuple[str,...]) -> None:
    if type(values) is not tuple or not 1<=len(values)<=128:
        raise ValueError("MST_853_BOUNDED_TEXT_INVENTORY")
    if any(not _id849(v) for v in values) or values!=tuple(sorted(set(values))):
        raise ValueError("MST_853_CANONICAL_TEXT_INVENTORY")

@dataclass(frozen=True)
class Manifest854:
    run: Run849
    versions: Versions850
    dataset: Dataset851
    study: Study852
    protocol: Protocol853

    def __post_init__(self) -> None:
        for value,expected in ((self.run,Run849),(self.versions,Versions850),
                               (self.dataset,Dataset851),(self.study,Study852),(self.protocol,Protocol853)):
            if type(value) is not expected:
                raise ValueError("MST_854_EXACT_MANIFEST_PART")
        self.run.__post_init__()
        self.versions.__post_init__()
        self.dataset.__post_init__()
        self.study.__post_init__()
        self.protocol.__post_init__()
        _scope854(self)

    @property
    def digest(self) -> str:
        return _digest849(asdict(self))


def _scope854(m: Manifest854) -> None:
    s,d,p = m.study,m.dataset,m.protocol
    if not d.coverage_start<=s.start<s.stop<=d.coverage_stop:
        raise ValueError("MST_854_STUDY_WITHIN_DATASET")
    if not s.start<=p.split.development.start<p.split.holdout.stop<=s.stop:
        raise ValueError("MST_854_SPLIT_WITHIN_STUDY")
    if m.run.created_at>p.split.development.start:
        raise ValueError("MST_854_PLAN_BEFORE_DEVELOPMENT")

@dataclass(frozen=True)
class Input855:
    manifest: Manifest854
    dataset_bytes: bytes

    def __post_init__(self) -> None:
        if type(self.manifest) is not Manifest854:
            raise ValueError("MST_855_EXACT_MANIFEST")
        self.manifest.__post_init__()
        if type(self.dataset_bytes) is not bytes or not 1<=len(self.dataset_bytes)<=16777216:
            raise ValueError("MST_855_BOUNDED_IMMUTABLE_DATASET")
        if sha256(self.dataset_bytes).hexdigest()!=self.manifest.dataset.dataset_digest:
            raise ValueError("MST_855_DATASET_HASH_MISMATCH")

    @property
    def digest(self) -> str:
        return _digest849((self.manifest.digest,self.manifest.dataset.dataset_digest))

class Kind856(str, Enum):
    EVENT = "EVENT"
    TRADE = "TRADE"
    SOURCE_ERROR = "SOURCE_ERROR"
    NON_FILL = "NON_FILL"
    AUDIT = "AUDIT"


@dataclass(frozen=True)
class Artifact856:
    kind: Kind856
    artifact_id: str
    content: bytes

    def __post_init__(self) -> None:
        if type(self.kind) is not Kind856 or not _id849(self.artifact_id):
            raise ValueError("MST_856_EXACT_ARTIFACT_ID")
        if type(self.content) is not bytes or not 1<=len(self.content)<=1048576:
            raise ValueError("MST_856_BOUNDED_IMMUTABLE_ARTIFACT")

    @property
    def digest(self) -> str:
        return sha256(self.content).hexdigest()


def inventory856(items: tuple[Artifact856,...]) -> tuple[tuple[str,str,str],...]:
    if type(items) is not tuple or not 1<=len(items)<=4096:
        raise ValueError("MST_856_BOUNDED_ARTIFACTS")
    rows = []
    for item in items:
        if type(item) is not Artifact856:
            raise ValueError("MST_856_EXACT_ARTIFACT")
        item.__post_init__()
        rows.append((item.kind.value,item.artifact_id,item.digest))
    if len({(k,i) for k,i,_ in rows})!=len(rows):
        raise ValueError("MST_856_UNIQUE_ARTIFACT_ID")
    if sum(len(i.content) for i in items)>16777216:
        raise ValueError("MST_856_BOUNDED_TOTAL_CONTENT")
    return tuple(sorted(rows))

@dataclass(frozen=True)
class Output857:
    inputs: Input855
    artifacts: tuple[Artifact856,...]
    counts: tuple[tuple[Kind856,int],...]
    completed_at: datetime

    def __post_init__(self) -> None:
        require_utc(self.completed_at)
        if type(self.inputs) is not Input855:
            raise ValueError("MST_857_EXACT_INPUT")
        self.inputs.__post_init__()
        if self.completed_at<self.inputs.manifest.study.stop:
            raise ValueError("MST_857_STUDY_NOT_COMPLETE")
        inventory856(self.artifacts)
        _counts857(self)

    @property
    def digest(self) -> str:
        return _digest849((self.inputs.digest,inventory856(self.artifacts),self.counts,self.completed_at))


def _counts857(o: Output857) -> None:
    if type(o.counts) is not tuple or len(o.counts)!=len(Kind856):
        raise ValueError("MST_857_EXPLICIT_ALL_KIND_COUNTS")
    for (kind,count),expected in zip(o.counts,Kind856):
        if kind is not expected or type(count) is not int or count<0:
            raise ValueError("MST_857_EXACT_KIND_COUNT")
        if count!=sum(a.kind is kind for a in o.artifacts):
            raise ValueError("MST_857_COUNT_MISMATCH")
    if not any(a.kind is Kind856.AUDIT for a in o.artifacts):
        raise ValueError("MST_857_AUDIT_REQUIRED")

@dataclass(frozen=True)
class Reproduction858:
    original_digest: str
    repeated_digest: str
    identical_artifacts: bool
    changed: tuple[tuple[str,str],...]
    scope: str = "SYNTHETIC_REPRODUCIBILITY_ONLY"
    historical_backtest_run: bool = False
    decision: str = "NO_TRADE"


def reproduce858(original: Output857, repeated: Output857) -> Reproduction858:
    if type(original) is not Output857 or type(repeated) is not Output857:
        raise ValueError("MST_858_EXACT_OUTPUTS")
    original.__post_init__()
    repeated.__post_init__()
    if original.inputs.digest!=repeated.inputs.digest:
        raise ValueError("MST_858_IDENTICAL_INPUT_REQUIRED")
    a = {(k,i):h for k,i,h in inventory856(original.artifacts)}
    b = {(k,i):h for k,i,h in inventory856(repeated.artifacts)}
    changed = tuple(sorted(k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)))
    return Reproduction858(original.digest,repeated.digest,not changed,changed)
