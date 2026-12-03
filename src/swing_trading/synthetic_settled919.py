"""§919–928 synthetic shared sell matching capped by released holdings; no trade authority."""
from dataclasses import asdict, dataclass
from fractions import Fraction

from .synthetic_shared_budget899 import BudgetTrace906,metrics907
from .synthetic_shared_sessions889 import Study892
from .synthetic_shared_sale909 import Lot909,LotKey909,Release910,lots909,_release910,visible910
from .synthetic_shared879 import Pool880
from .synthetic_execution659 import Liquidity663,SimulatedFill665,OrderState666,_eligible664
from .vn_backtest_execution_fixture import VNAction


@dataclass(frozen=True)
class SellPlan919:
    buys: BudgetTrace906
    sells: Study892
    releases: tuple[Release910,...]

    def __post_init__(self) -> None:
        if type(self.buys) is not BudgetTrace906 or type(self.sells) is not Study892:
            raise ValueError("MST_919_EXACT_PLANS")
        if metrics907(self.buys).reserved:
            raise ValueError("MST_919_OPEN_BUY_RESERVATION")
        self.sells.__post_init__()
        self._scope()
        self._identity()
        self._releases()

    def _scope(self) -> None:
        b = self.buys.budget.replay.study.orders.calendar
        s = self.sells.orders.calendar
        x,y = b.pools[-1],s.pools[0]
        if x.side is not VNAction.BUY or y.side is not VNAction.EXIT_LONG_SELL:
            raise ValueError("MST_919_EXACT_SIDE")
        if (x.instrument,x.strategy,x.evidence.session.venue)!=(y.instrument,y.strategy,y.evidence.session.venue):
            raise ValueError("MST_919_EXACT_HOLDING_SCOPE")
        if y.evidence.session.opened_utc<b.cutoff or y.evidence.session.session_index<=x.evidence.session.session_index:
            raise ValueError("MST_919_DISJOINT_SESSIONS")
        if any(c.order.submitted_utc<b.cutoff for c in self.sells.orders.contenders):
            raise ValueError("MST_919_CAUSAL_SELL")

    def _identity(self) -> None:
        b,s = self.buys.budget.replay.study.orders,self.sells.orders
        for field in ("order_id","alert_id"):
            if {getattr(c.order,field) for c in b.contenders}&{getattr(c.order,field) for c in s.contenders}:
                raise ValueError("MST_919_REUSED_ORDER_ALERT")
        before = {q.observation_id for p in b.calendar.pools for q in p.evidence.observations}
        after = {q.observation_id for p in s.calendar.pools for q in p.evidence.observations}
        if before&after:
            raise ValueError("MST_919_REUSED_QUOTE")

    def _releases(self) -> None:
        lots = {l.key:l for l in lots909(self.buys)}
        if type(self.releases) is not tuple or len(self.releases)>len(lots):
            raise ValueError("MST_919_BOUNDED_RELEASES")
        keys = []
        for r in self.releases:
            if type(r) is not Release910 or r.key not in lots:
                raise ValueError("MST_919_EXACT_RELEASE")
            _release910(r,lots[r.key],self.sells.orders.calendar.cutoff)
            keys.append(r.key)
        if keys!=sorted(set(keys)):
            raise ValueError("MST_919_CANONICAL_RELEASES")
