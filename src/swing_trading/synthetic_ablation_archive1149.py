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
