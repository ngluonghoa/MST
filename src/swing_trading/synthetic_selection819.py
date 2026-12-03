"""§819–828 synthetic candidate comparison and holdout evidence, never trade authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_portfolio669 import _encode678
from .synthetic_temporal809 import Selection817


def _digest819(value: object) -> str:
    raw = json.dumps(value,default=_encode678,sort_keys=True,separators=(",",":"))
    return sha256(raw.encode("utf-8")).hexdigest()


def _id819(value: str) -> bool:
    return type(value) is str and bool(value.strip()) and len(value)<=256


@dataclass(frozen=True)
class Candidate819:
    candidate_id: str
    parameters: tuple[tuple[str,Fraction],...]

    def __post_init__(self) -> None:
        if not _id819(self.candidate_id):
            raise ValueError("MST_819_EXACT_CANDIDATE_ID")
        if type(self.parameters) is not tuple or not 1<=len(self.parameters)<=128:
            raise ValueError("MST_819_BOUNDED_PARAMETERS")
        for pair in self.parameters:
            if type(pair) is not tuple or len(pair)!=2 or not _id819(pair[0]) or type(pair[1]) is not Fraction:
                raise ValueError("MST_819_EXACT_PARAMETER")
        keys = tuple(k for k,_ in self.parameters)
        if keys!=tuple(sorted(set(keys))):
            raise ValueError("MST_819_CANONICAL_UNIQUE_PARAMETERS")

    @property
    def digest(self) -> str:
        return _digest819(asdict(self))

@dataclass(frozen=True)
class Family820:
    selection: Selection817
    candidates: tuple[Candidate819,...]
    declared_at: datetime
    objective: str = "MAX_MEAN_SYNTHETIC_NET_R"

    def __post_init__(self) -> None:
        require_utc(self.declared_at)
        if type(self.selection) is not Selection817:
            raise ValueError("MST_820_EXACT_SELECTION")
        self.selection.__post_init__()
        if self.declared_at>self.selection.plan.development.start:
            raise ValueError("MST_820_FAMILY_BEFORE_DEVELOPMENT")
        if self.objective!="MAX_MEAN_SYNTHETIC_NET_R":
            raise ValueError("MST_820_EXPLICIT_OBJECTIVE")
        _candidates820(self)

    @property
    def digest(self) -> str:
        return _digest819((tuple(asdict(c) for c in self.candidates),
                           self.declared_at,self.objective))


def _candidates820(family: Family820) -> None:
    if type(family.candidates) is not tuple or not 1<=len(family.candidates)<=4096:
        raise ValueError("MST_820_BOUNDED_FAMILY")
    for c in family.candidates:
        if type(c) is not Candidate819:
            raise ValueError("MST_820_EXACT_CANDIDATE")
        c.__post_init__()
    if tuple(c.candidate_id for c in family.candidates)!=family.selection.candidate_ids:
        raise ValueError("MST_820_EXACT_CANDIDATE_INVENTORY")
    if len({c.parameters for c in family.candidates})!=len(family.candidates):
        raise ValueError("MST_820_DISTINCT_PARAMETER_CONFIGURATIONS")

def _sha821(value: str) -> bool:
    return type(value) is str and len(value)==64 and all(c in "0123456789abcdef" for c in value)


@dataclass(frozen=True)
class Score821:
    candidate_digest: str
    sample_id: str
    net_r: Fraction
    known_at: datetime
    synthetic_only: bool = True

    def __post_init__(self) -> None:
        require_utc(self.known_at)
        if not _sha821(self.candidate_digest) or not _id819(self.sample_id):
            raise ValueError("MST_821_EXACT_SCORE_IDENTITY")
        if type(self.net_r) is not Fraction or self.synthetic_only is not True:
            raise ValueError("MST_821_EXACT_SYNTHETIC_OUTCOME")

@dataclass(frozen=True)
class Matrix822:
    family: Family820
    scores: tuple[Score821,...]

    def __post_init__(self) -> None:
        if type(self.family) is not Family820:
            raise ValueError("MST_822_EXACT_FAMILY")
        self.family.__post_init__()
        _matrix822(self)


def _matrix822(matrix: Matrix822) -> None:
    f = matrix.family
    samples = {s.sample_id:s for s in f.selection.samples if s.sample_id in f.selection.scoring_ids}
    candidates = {c.digest for c in f.candidates}
    if type(matrix.scores) is not tuple or len(matrix.scores)>131072:
        raise ValueError("MST_822_BOUNDED_SCORE_MATRIX")
    if len(matrix.scores)!=len(samples)*len(candidates):
        raise ValueError("MST_822_COMPLETE_SCORE_MATRIX")
    seen: set[tuple[str,str]] = set()
    for score in matrix.scores:
        _cell822(score,samples,candidates,f.selection.frozen_at,seen)


from .synthetic_temporal809 import Footprint811


def _cell822(score: Score821, samples: dict[str,Footprint811], candidates: set[str],
             freeze: datetime, seen: set[tuple[str,str]]) -> None:
    if type(score) is not Score821:
        raise ValueError("MST_822_EXACT_SCORE")
    score.__post_init__()
    key = score.candidate_digest,score.sample_id
    s = samples.get(score.sample_id)
    if s is None or score.candidate_digest not in candidates or key in seen:
        raise ValueError("MST_822_EXACT_UNIQUE_VALIDATION_CELL")
    if not s.exposure_end<=score.known_at<=freeze:
        raise ValueError("MST_822_CAUSAL_SCORE_KNOWLEDGE")
    seen.add(key)

@dataclass(frozen=True)
class CandidateMetrics823:
    candidate_id: str
    candidate_digest: str
    count: int
    mean_net_r: Fraction
    wins: int
    losses: int
    flats: int


def _metrics823(candidate: Candidate819, values: tuple[Fraction,...]) -> CandidateMetrics823:
    return CandidateMetrics823(candidate.candidate_id,candidate.digest,len(values),
                               sum(values,Fraction(0))/len(values),
                               sum(v>0 for v in values),sum(v<0 for v in values),sum(v==0 for v in values))


def validation_metrics823(matrix: Matrix822) -> tuple[CandidateMetrics823,...]:
    if type(matrix) is not Matrix822:
        raise ValueError("MST_823_EXACT_MATRIX")
    matrix.__post_init__()
    groups: dict[str,list[Fraction]] = {}
    for score in matrix.scores:
        groups.setdefault(score.candidate_digest,[]).append(score.net_r)
    return tuple(_metrics823(c,tuple(groups[c.digest])) for c in matrix.family.candidates)

@dataclass(frozen=True)
class VerifiedSelection824:
    matrix: Matrix822

    def __post_init__(self) -> None:
        metrics = validation_metrics823(self.matrix)
        winner = min(metrics,key=lambda r:(-r.mean_net_r,r.candidate_id))
        if winner.candidate_id!=self.matrix.family.selection.selected_id:
            raise ValueError("MST_824_DECLARED_OBJECTIVE_WINNER")

    @property
    def selected(self) -> Candidate819:
        f = self.matrix.family
        return next(c for c in f.candidates if c.candidate_id==f.selection.selected_id)

from .synthetic_experiment709 import BootstrapPolicy716, nominal_mean_interval716


@dataclass(frozen=True)
class PairedDelta825:
    comparator: str
    count: int
    mean_delta: Fraction
    nominal_interval: tuple[Fraction,Fraction] | None
    assumption_verified: bool = False


def paired_deltas825(verified: VerifiedSelection824, policy: BootstrapPolicy716) -> tuple[PairedDelta825,...]:
    if type(verified) is not VerifiedSelection824 or type(policy) is not BootstrapPolicy716:
        raise ValueError("MST_825_EXACT_COMPARISON_POLICY")
    verified.__post_init__()
    policy.__post_init__()
    rows = {(s.candidate_digest,s.sample_id):s.net_r for s in verified.matrix.scores}
    winner = verified.selected.digest
    ids = verified.matrix.family.selection.scoring_ids
    result = []
    for c in verified.matrix.family.candidates:
        if c.digest!=winner:
            delta = tuple(rows[winner,i]-rows[c.digest,i] for i in ids)
            result.append(PairedDelta825(c.candidate_id,len(delta),sum(delta,Fraction(0))/len(delta),
                                        nominal_mean_interval716(delta,policy)))
    return tuple(result)

@dataclass(frozen=True)
class Freeze826:
    family_digest: str
    selected_digest: str
    validation_count: int
    candidate_count: int
    digest: str


def freeze826(verified: VerifiedSelection824) -> Freeze826:
    if type(verified) is not VerifiedSelection824:
        raise ValueError("MST_826_EXACT_VERIFIED_SELECTION")
    verified.__post_init__()
    m = verified.matrix
    scores = tuple(asdict(s) for s in sorted(m.scores,key=lambda s:(s.candidate_digest,s.sample_id)))
    digest = _digest819((m.family.digest,asdict(m.family.selection),scores))
    return Freeze826(m.family.digest,verified.selected.digest,len(m.family.selection.scoring_ids),
                     len(m.family.candidates),digest)

from .synthetic_temporal809 import holdout_review818


@dataclass(frozen=True)
class Holdout827:
    verified: VerifiedSelection824
    frozen: Freeze826
    samples: tuple[Footprint811,...]
    scores: tuple[Score821,...]
    as_of: datetime

    def __post_init__(self) -> None:
        require_utc(self.as_of)
        if type(self.frozen) is not Freeze826 or self.frozen!=freeze826(self.verified):
            raise ValueError("MST_827_EXACT_PRECOMMITTED_FREEZE")
        review = holdout_review818(self.verified.matrix.family.selection,self.samples,self.as_of)
        if not review.eligible_ids:
            raise ValueError("MST_827_NO_ELIGIBLE_HOLDOUT")
        _holdout_scores827(self,review.eligible_ids)


def _holdout_scores827(evidence: Holdout827, ids: tuple[str,...]) -> None:
    if type(evidence.scores) is not tuple or len(evidence.scores)!=len(ids):
        raise ValueError("MST_827_COMPLETE_HOLDOUT_SCORES")
    eligible = {s.sample_id:s for s in evidence.samples if s.sample_id in ids}
    seen: set[tuple[str,str]] = set()
    for s in evidence.scores:
        _cell822(s,eligible,{evidence.frozen.selected_digest},evidence.as_of,seen)

@dataclass(frozen=True)
class HoldoutResult828:
    frozen: Freeze826
    validation: CandidateMetrics823
    holdout: CandidateMetrics823
    mean_change: Fraction
    purged_count: int
    evidence_digest: str
    scope: str = "SYNTHETIC_MATCHED_SELECTION_AND_HOLDOUT_ONLY"
    historical_backtest_run: bool = False
    decision: str = "NO_TRADE"


def holdout_result828(evidence: Holdout827) -> HoldoutResult828:
    if type(evidence) is not Holdout827:
        raise ValueError("MST_828_EXACT_HOLDOUT_EVIDENCE")
    evidence.__post_init__()
    v = evidence.verified
    review = holdout_review818(v.matrix.family.selection,evidence.samples,evidence.as_of)
    validation = next(m for m in validation_metrics823(v.matrix) if m.candidate_digest==v.selected.digest)
    holdout = _metrics823(v.selected,tuple(s.net_r for s in evidence.scores))
    scores = tuple(asdict(s) for s in sorted(evidence.scores,key=lambda s:s.sample_id))
    digest = _digest819((asdict(evidence.frozen),review.evidence_digest,scores))
    return HoldoutResult828(evidence.frozen,validation,holdout,
                            holdout.mean_net_r-validation.mean_net_r,len(review.purged_ids),digest)
