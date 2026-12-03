"""Matched synthetic observed equity benchmark; no market drawdown authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from fractions import Fraction

from .replay import require_utc
from .synthetic_chain_benchmark1049 import Study1050, matched1052, Return1053, Comparison1055, comparison1055
from .synthetic_multi_cycles1029 import CycleMarks1037, ChainMarked1037, marked1037
from .synthetic_constrained_mark949 import Sample954, Equity953, Drawdown956, _revision_inventory955
from .synthetic_portfolio_actions689 import Mark695
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class PairedMarks1059:
    primary: tuple[CycleMarks1037, ...]
    reference: tuple[CycleMarks1037, ...]

    def __post_init__(self) -> None:
        if type(self.primary) is not tuple or type(self.reference) is not tuple:
            raise ValueError("MST_1059_TYPED_MARK_INVENTORY")
        if not 1 <= len(self.primary) == len(self.reference) <= 64:
            raise ValueError("MST_1059_MATCHED_CYCLE_COUNT")
        for a,b in zip(self.primary,self.reference):
            if type(a) is not CycleMarks1037 or type(b) is not CycleMarks1037:
                raise ValueError("MST_1059_EXACT_CYCLE_MARKS")
            if type(a.max_age_seconds) is not int or type(b.max_age_seconds) is not int:
                raise ValueError("MST_1059_TYPED_FRESHNESS")
            if a.max_age_seconds != b.max_age_seconds or a.max_age_seconds < 0:
                raise ValueError("MST_1059_COMMON_FRESHNESS_POLICY")


def _clock1060(samples: tuple[Sample954, ...]) -> tuple[datetime, ...]:
    if type(samples) is not tuple or not 1 <= len(samples) <= 4096:
        raise ValueError("MST_1060_BOUNDED_SAMPLE_CLOCK")
    if any(type(s) is not Sample954 for s in samples):
        raise ValueError("MST_1060_EXACT_SAMPLE")
    times = tuple(s.at for s in samples)
    for at in times:
        require_utc(at)
    if times != tuple(sorted(set(times))):
        raise ValueError("MST_1060_STRICT_PHASE_CLOCK")
    return times


def clocks1060(pair: PairedMarks1059) -> tuple[tuple[tuple[datetime,...],tuple[datetime,...]], ...]:
    if type(pair) is not PairedMarks1059:
        raise ValueError("MST_1060_EXACT_PAIRED_MARKS")
    pair.__post_init__()
    result = []
    for a,b in zip(pair.primary,pair.reference):
        buy,sell = _clock1060(a.buy),_clock1060(a.sell)
        if (buy,sell) != (_clock1060(b.buy),_clock1060(b.sell)) or buy[-1] != sell[0]:
            raise ValueError("MST_1060_MATCHED_PHASE_CLOCK")
        result.append((buy,sell))
    return tuple(result)


def _marks1061(sample: Sample954) -> dict[tuple[str,str],Mark695]:
    if type(sample.marks) is not tuple:
        raise ValueError("MST_1061_TYPED_MARKS")
    found: dict[tuple[str,str],Mark695] = {}
    for m in sample.marks:
        if type(m) is not Mark695:
            raise ValueError("MST_1061_EXACT_MARK")
        m.__post_init__()
        k = (m.instrument_id,m.venue)
        if k in found:
            raise ValueError("MST_1061_DUPLICATE_MARK_SCOPE")
        found[k] = m
    return found


def evidence1061(pair: PairedMarks1059) -> tuple[Mark695,...]:
    clocks1060(pair)
    all_samples = []
    for a,b in zip(pair.primary,pair.reference):
        for x,y in zip(a.buy+a.sell,b.buy+b.sell):
            left,right = _marks1061(x),_marks1061(y)
            if any(left[k] != right[k] for k in left.keys() & right.keys()):
                raise ValueError("MST_1061_EXACT_COMMON_RAW_MARK")
            all_samples.extend((x,y))
    return _revision_inventory955(tuple(all_samples))


@dataclass(frozen=True)
class Paths1062:
    primary: ChainMarked1037
    reference: ChainMarked1037
    revisions: tuple[Mark695,...]


def marked1062(study: Study1050, pair: PairedMarks1059) -> Paths1062:
    windows = matched1052(study)
    revisions = evidence1061(pair)
    if len(pair.primary) != len(windows):
        raise ValueError("MST_1062_EXACT_STUDY_MARK_INVENTORY")
    a = marked1037(study.primary,pair.primary)
    b = a if study.primary is study.reference and pair.primary is pair.reference else marked1037(study.reference,pair.reference)
    return Paths1062(a,b,revisions)
