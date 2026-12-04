"""Content-addressed synthetic benchmark review archive; no external data authority."""
from dataclasses import asdict
import json

from .synthetic_benchmark_bundle1099 import ReviewInput1099
from .synthetic_portfolio669 import _encode678


def fixture_bytes1109(inputs: ReviewInput1099) -> bytes:
    if type(inputs) is not ReviewInput1099:
        raise ValueError("MST_1109_EXACT_REVIEW_INPUT")
    inputs.__post_init__()
    data = json.dumps(asdict(inputs),default=_encode678,sort_keys=True,
                      separators=(",",":")).encode("utf-8")
    if not 1 <= len(data) <= 16777216:
        raise ValueError("MST_1109_BOUNDED_FIXTURE_BYTES")
    return data


from dataclasses import dataclass
from .synthetic_manifest849 import Input855


@dataclass(frozen=True)
class ArchiveInput1110:
    review: ReviewInput1099
    manifest_input: Input855

    def __post_init__(self) -> None:
        if type(self.manifest_input) is not Input855:
            raise ValueError("MST_1110_EXACT_MANIFEST_INPUT")
        self.manifest_input.__post_init__()
        if self.manifest_input.dataset_bytes!=fixture_bytes1109(self.review):
            raise ValueError("MST_1110_EXACT_SYNTHETIC_FIXTURE_BINDING")


from .synthetic_chain_benchmark1049 import matched1052, Window1051


def windows1111(archive: ArchiveInput1110) -> tuple[Window1051,...]:
    if type(archive) is not ArchiveInput1110:
        raise ValueError("MST_1111_EXACT_ARCHIVE_INPUT")
    archive.__post_init__()
    manifest = archive.manifest_input.manifest
    rows = matched1052(archive.review.study)
    if archive.review.study.benchmark.frozen_utc>rows[0].start or manifest.run.created_at>rows[0].start:
        raise ValueError("MST_1111_PREDECLARED_REVIEW")
    if any(not manifest.study.start<=r.start<r.end<manifest.study.stop for r in rows):
        raise ValueError("MST_1111_EXACT_DECLARED_CYCLE_COVERAGE")
    return rows


from .synthetic_universe829 import Instrument829


def instruments1112(archive: ArchiveInput1110) -> tuple[Instrument829,...]:
    m = archive.manifest_input.manifest.study
    seen: set[Instrument829] = set()
    for chain in (archive.review.study.primary,archive.review.study.reference):
        for cycle in chain.cycles:
            for book in cycle.plan.books:
                p = book.replay.plan
                for cal in (p.buys.budget.replay.study.orders.calendar,p.sells.orders.calendar):
                    seen.update(Instrument829(q.instrument,q.evidence.session.venue) for q in cal.pools)
    allowed = set(m.universe)-{i for i,_ in m.exclusions}
    if not seen or not seen<=allowed:
        raise ValueError("MST_1112_EXACT_DECLARED_INSTRUMENT_SCOPE")
    return tuple(sorted(seen))


def protocol1113(archive: ArchiveInput1110) -> tuple[str,int]:
    windows1111(archive)
    instruments1112(archive)
    p = archive.manifest_input.manifest.protocol
    baseline = archive.review.study.benchmark.baseline_id
    if baseline not in p.benchmarks:
        raise ValueError("MST_1113_DECLARED_BASELINE_REQUIRED")
    if p.seed!=archive.review.policy.seed:
        raise ValueError("MST_1113_EXACT_BOOTSTRAP_SEED")
    return baseline,p.seed


from .synthetic_benchmark_bundle1099 import Review1107, review1107
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class BoundReview1114:
    manifest_digest: str
    fixture_digest: str
    review: Review1107
    digest: str
    scope: str = "SYNTHETIC_BENCHMARK_ARCHIVE_ONLY"
    historical_backtest_run: bool = False
    out_of_sample_verified: bool = False
    decision: str = "NO_TRADE"


def bound1114(archive: ArchiveInput1110) -> BoundReview1114:
    protocol1113(archive)
    m = archive.manifest_input
    r = review1107(archive.review)
    if r.input_digest!=m.manifest.dataset.dataset_digest:
        raise ValueError("MST_1114_EXACT_FIXTURE_DIGEST")
    digest = _digest849((m.manifest.digest,m.digest,r.digest))
    return BoundReview1114(m.manifest.digest,m.manifest.dataset.dataset_digest,r,digest)


from .synthetic_manifest849 import _hex849


def inventory1115(bound: BoundReview1114) -> tuple[tuple[str,str],...]:
    if type(bound) is not BoundReview1114:
        raise ValueError("MST_1115_EXACT_BOUND_REVIEW")
    v = bound.review.views
    pairs = (("costs",v.costs.digest),("execution",v.execution.digest),
             ("marked",v.marked.digest),("regimes",v.regimes.digest),("settled",v.settled.digest))
    if any(not _hex849(digest,64) for _,digest in pairs):
        raise ValueError("MST_1115_EXACT_COMPONENT_DIGEST")
    return pairs


from .synthetic_manifest849 import Artifact856, Kind856


def audit1116(bound: BoundReview1114) -> Artifact856:
    components = inventory1115(bound)
    r = bound.review
    if bound.decision!="NO_TRADE" or bound.historical_backtest_run is not False or bound.out_of_sample_verified is not False:
        raise ValueError("MST_1116_NO_EXTERNAL_AUTHORITY")
    payload = {"schema":"mst.synthetic.benchmark.review.v1",
               "manifest_digest":bound.manifest_digest,"fixture_digest":bound.fixture_digest,
               "bound_digest":bound.digest,"review_digest":r.digest,"baseline_id":r.baseline_id,
               "component_digests":components,"active_return":r.active_return,
               "closed_lots":r.closed_lots,"realized_shares":r.realized_shares,
               "holding_seconds":r.holding_seconds,"decision":"NO_TRADE",
               "historical_backtest_run":False,"out_of_sample_verified":False,
               "scope":"SYNTHETIC_AGGREGATE_AUDIT_ONLY"}
    data = json.dumps(payload,default=_encode678,sort_keys=True,separators=(",",":")).encode("utf-8")
    return Artifact856(Kind856.AUDIT,"matched-benchmark-review",data)


from datetime import datetime
from .synthetic_manifest849 import Output857


def output1117(archive: ArchiveInput1110, completed_at: datetime) -> Output857:
    bound = bound1114(archive)
    artifact = audit1116(bound)
    counts = tuple((k,int(k is Kind856.AUDIT)) for k in Kind856)
    return Output857(archive.manifest_input,(artifact,),counts,completed_at)


def verify1118(archive: ArchiveInput1110, supplied: Output857) -> Output857:
    if type(supplied) is not Output857:
        raise ValueError("MST_1118_EXACT_OUTPUT")
    supplied.__post_init__()
    if supplied.inputs!=archive.manifest_input:
        raise ValueError("MST_1118_EXACT_ARCHIVE_INPUT")
    expected = output1117(archive,supplied.completed_at)
    if expected!=supplied:
        raise ValueError("MST_1118_EXACT_REBUILT_OUTPUT")
    return expected
