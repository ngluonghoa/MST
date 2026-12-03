"""§889–898 causal synthetic multi-session shared matching; no trade authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction

from .replay import require_utc
from .synthetic_shared879 import (Pool880, Contender879, Queue881, Terminals882,
                                 Allocation884, _allocate884, Remaining883)
from .synthetic_execution659 import (Terminal666, SimulatedFill665,
                                     OrderState666, reconcile_order666, fill_cash667)
from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class Calendar889:
    pools: tuple[Pool880,...]
    cutoff: datetime

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.pools) is not tuple or not 1 <= len(self.pools) <= 64:
            raise ValueError("MST_889_BOUNDED_SESSIONS")
        for pool in self.pools:
            if type(pool) is not Pool880:
                raise ValueError("MST_889_EXACT_POOL")
            pool.__post_init__()
        self._sequence()

    def _sequence(self) -> None:
        for a,b in zip(self.pools,self.pools[1:]):
            x,y = a.evidence.session,b.evidence.session
            if x.closed_utc > y.opened_utc or x.session_index+1 != y.session_index:
                raise ValueError("MST_889_CONSECUTIVE_SESSIONS")
            if a.cutoff != x.closed_utc:
                raise ValueError("MST_889_CLOSED_PRIOR_SESSION")
        if self.pools[-1].cutoff != self.cutoff:
            raise ValueError("MST_889_EXACT_FINAL_CUTOFF")

def _scope890(pool: Pool880) -> tuple[object,...]:
    s,t = pool.evidence.session,pool.evidence.terms
    return pool.instrument,pool.strategy,pool.side,s.venue,s.calendar_revision,t.lot


def validate_scope890(calendar: Calendar889) -> None:
    if type(calendar) is not Calendar889:
        raise ValueError("MST_890_EXACT_CALENDAR")
    calendar.__post_init__()
    expected = _scope890(calendar.pools[0])
    if any(_scope890(p)!=expected for p in calendar.pools):
        raise ValueError("MST_890_STABLE_SHARED_SCOPE")
    ids = tuple(q.observation_id for p in calendar.pools for q in p.evidence.observations)
    if len(set(ids)) != len(ids):
        raise ValueError("MST_890_GLOBAL_QUOTE_ID")
