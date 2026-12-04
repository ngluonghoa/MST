"""Synthetic A/B/C case-level comparison archive; never measured live performance."""
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from fractions import Fraction
import json

from .synthetic_ablation839 import (Ablation843, Mode840, Observation842, Trial842,
                                    Opportunity839, ablation_report848, _seconds845)


@dataclass(frozen=True)
class Support1149:
    case: Opportunity839
    incomplete_modes: tuple[Mode840,...]

    @property
    def comparable(self) -> bool:
        return not self.incomplete_modes


def support1149(a: Ablation843) -> tuple[Support1149,...]:
    if type(a) is not Ablation843:
        raise ValueError("MST_1149_TYPED_ABLATION")
    a.__post_init__()
    cells = {(t.case_id,t.mode):t for t in a.trials}
    return tuple(Support1149(c,tuple(m for m in Mode840 if cells[c.case_id,m].state is Observation842.INCOMPLETE))
                 for c in sorted(a.workload.cases,key=lambda x:x.case_id))

@dataclass(frozen=True)
class PairRow1150:
    case_id: str
    baseline: Mode840
    comparison: Mode840
    common: bool
    baseline_net_r: Fraction | None
    comparison_net_r: Fraction | None
    delta: Fraction | None
    disposition: str


def pairs1150(a: Ablation843) -> tuple[PairRow1150,...]:
    support = support1149(a)
    cells = {(t.case_id,t.mode):t for t in a.trials}
    modes = tuple(Mode840)
    return tuple(_pair1150(s,cells[s.case.case_id,b],cells[s.case.case_id,c])
                 for i,b in enumerate(modes) for c in modes[i+1:] for s in support)


def _pair1150(s: Support1149, b: Trial842, c: Trial842) -> PairRow1150:
    delta = None
    disposition = "COMMON_SUPPORT_EXCLUDED"
    if s.comparable:
        disposition = "OUTCOME_NOT_AVAILABLE"
        if b.net_r is not None and c.net_r is not None:
            delta = c.net_r-b.net_r
            disposition = "PAIRED_OUTCOME"
    return PairRow1150(s.case.case_id,b.mode,c.mode,s.comparable,b.net_r,c.net_r,delta,disposition)
