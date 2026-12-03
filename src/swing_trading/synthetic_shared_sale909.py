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
