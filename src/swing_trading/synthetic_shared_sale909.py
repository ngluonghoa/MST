"""§909–918 shared synthetic liquidation reconciliation; no real settlement or trade authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction

from .replay import require_utc
from .synthetic_shared_budget899 import BudgetTrace906, metrics907, fill_cost900
from .synthetic_shared_sessions889 import Replay895, lifecycle896
from .synthetic_execution659 import SimulatedFill665, fill_cash667
from .synthetic_manifest849 import _digest849
from .vn_backtest_execution_fixture import VNAction


LotKey909 = tuple[str,str]


@dataclass(frozen=True)
class Lot909:
    acquisition: SimulatedFill665
    cost: Fraction

    @property
    def key(self) -> LotKey909:
        return self.acquisition.order_id,self.acquisition.observation_id


def lots909(trace: BudgetTrace906) -> tuple[Lot909,...]:
    metrics907(trace)
    b = trace.budget
    costs = {(o,q):cost for o,q,cost in fill_cost900(b)}
    lots = tuple(Lot909(f,costs[(f.order_id,f.observation_id)])
                 for row in lifecycle896(b.replay) for f in row.fills)
    if len({x.key for x in lots})!=len(lots):
        raise ValueError("MST_909_DUPLICATE_ACQUISITION")
    return tuple(sorted(lots,key=lambda x:(x.acquisition.known_utc,x.key)))

@dataclass(frozen=True)
class Release910:
    key: LotKey909
    session_index: int
    known_at: datetime
    revision: str

    def __post_init__(self) -> None:
        require_utc(self.known_at)
        if type(self.key) is not tuple or len(self.key)!=2 or any(type(x) is not str or not x for x in self.key):
            raise ValueError("MST_910_EXACT_LOT_KEY")
        if type(self.session_index) is not int or self.session_index<0:
            raise ValueError("MST_910_EXACT_RELEASE_SESSION")
        if type(self.revision) is not str or not self.revision.strip():
            raise ValueError("MST_910_EXPLICIT_REVISION")


def _release910(release: Release910,lot: Lot909,cutoff: datetime) -> None:
    if type(release) is not Release910 or release.key!=lot.key:
        raise ValueError("MST_910_EXACT_RELEASE_LOT")
    release.__post_init__()
    f = lot.acquisition
    if release.session_index<f.session_index or not f.known_utc<=release.known_at<=cutoff:
        raise ValueError("MST_910_CAUSAL_RELEASE")


def visible910(release: Release910,lot: Lot909,session_index: int,at: datetime) -> bool:
    require_utc(at)
    _release910(release,lot,max(at,release.known_at))
    return release.known_at<=at and release.session_index<=session_index
