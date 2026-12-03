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

def _available920(lots: tuple[Lot909,...],releases: dict[LotKey909,Release910],
                  q: Liquidity663,consumed: dict[LotKey909,int]) -> tuple[tuple[Lot909,int],...]:
    result = []
    for lot in lots:
        used = consumed.get(lot.key,0)
        if not 0<=used<=lot.acquisition.shares:
            raise ValueError("MST_920_NO_OVERSELL")
        r = releases.get(lot.key)
        if r is not None and visible910(r,lot,q.session_index,q.known_utc):
            result.append((lot,lot.acquisition.shares-used))
    return tuple(result)


def capacity920(plan: SellPlan919) -> tuple[tuple[str,int],...]:
    if type(plan) is not SellPlan919:
        raise ValueError("MST_920_EXACT_PLAN")
    plan.__post_init__()
    lots = lots909(plan.buys)
    releases = {r.key:r for r in plan.releases}
    quotes = tuple(q for p in plan.sells.orders.calendar.pools for q in p.evidence.observations)
    if len(lots)*len(quotes)>65536:
        raise ValueError("MST_920_BOUNDED_WORK")
    return tuple((q.observation_id,sum(n for _,n in _available920(lots,releases,q,{}))) for q in quotes)

def _eligible921(plan: SellPlan919,pool: Pool880,q: Liquidity663,remaining: dict[str,int]) -> tuple[str,...]:
    terminals = {t.order_id:t for t in plan.sells.terminals}
    result = []
    for c in plan.sells.orders.contenders:
        o = c.order
        t = terminals.get(o.order_id)
        if remaining[o.order_id]<=0 or (t is not None and t.event_utc<=q.event_utc):
            continue
        if _eligible664(o,pool.evidence.terms,pool.evidence.session,q,pool.cutoff):
            result.append(o.order_id)
    return tuple(result)


def eligibility921(plan: SellPlan919) -> tuple[tuple[str,tuple[str,...]],...]:
    if type(plan) is not SellPlan919:
        raise ValueError("MST_921_EXACT_PLAN")
    plan.__post_init__()
    remaining = {c.order.order_id:c.order.shares for c in plan.sells.orders.contenders}
    return tuple((q.observation_id,_eligible921(plan,p,q,remaining))
                 for p in plan.sells.orders.calendar.pools for q in p.evidence.observations)

from .synthetic_shared879 import _fill884


def _quote_fills922(plan: SellPlan919,pool: Pool880,q: Liquidity663,
                    remaining: dict[str,int],settled: int) -> tuple[SimulatedFill665,...]:
    lot = pool.evidence.terms.lot
    capacity = min(q.available_shares,settled)//lot*lot
    orders = {c.order.order_id:c.order for c in plan.sells.orders.contenders}
    rows = []
    for key in _eligible921(plan,pool,q,remaining):
        if capacity<lot:
            break
        f = _fill884(pool,orders[key],q,capacity,remaining[key])
        rows.append(f)
        capacity -= f.shares
    return tuple(rows)


def preview922(plan: SellPlan919,index: int) -> tuple[SimulatedFill665,...]:
    capacities = dict(capacity920(plan))
    quotes = tuple((p,q) for p in plan.sells.orders.calendar.pools for q in p.evidence.observations)
    if type(index) is not int or not 0<=index<len(quotes):
        raise ValueError("MST_922_EXACT_QUOTE_INDEX")
    p,q = quotes[index]
    remaining = {c.order.order_id:c.order.shares for c in plan.sells.orders.contenders}
    return _quote_fills922(plan,p,q,remaining,capacities[q.observation_id])

from .synthetic_shared_sale909 import Sale914,_allocate914
from .synthetic_execution659 import fill_cash667


def _consume923(plan: SellPlan919,pool: Pool880,q: Liquidity663,
                fills: tuple[SimulatedFill665,...],lots: tuple[Lot909,...],
                releases: dict[LotKey909,Release910],consumed: dict[LotKey909,int],
                remaining: dict[str,int]) -> tuple[Sale914,...]:
    rows = []
    multiplier = Fraction(plan.buys.budget.config.unit_multiplier)
    for f in fills:
        allocations = _allocate914(f,_available920(lots,releases,q,consumed),consumed)
        proceeds = fill_cash667(f,pool.evidence.terms,f.known_utc).cash_delta*multiplier
        if proceeds<0:
            raise ValueError("MST_923_NONNEGATIVE_PROCEEDS")
        remaining[f.order_id] -= f.shares
        rows.append(Sale914(f,allocations,proceeds))
    return tuple(rows)


def first_sales923(plan: SellPlan919) -> tuple[Sale914,...]:
    fills = preview922(plan,0)
    p = next(p for p in plan.sells.orders.calendar.pools if p.evidence.observations)
    q = p.evidence.observations[0]
    return _consume923(plan,p,q,fills,lots909(plan.buys),{r.key:r for r in plan.releases},{},
                       {c.order.order_id:c.order.shares for c in plan.sells.orders.contenders})

@dataclass(frozen=True)
class Quote924:
    observation_id: str
    supplied: int
    settled_before: int
    eligible_remaining: int
    sales: tuple[Sale914,...]
    unallocated: int

    @property
    def filled(self) -> int:
        return sum(s.fill.shares for s in self.sales)


def _quote924(plan: SellPlan919,p: Pool880,q: Liquidity663,
               lots: tuple[Lot909,...],releases: dict[LotKey909,Release910],
               consumed: dict[LotKey909,int],remaining: dict[str,int]) -> Quote924:
    settled = sum(n for _,n in _available920(lots,releases,q,consumed))
    eligible = sum(remaining[k] for k in _eligible921(plan,p,q,remaining))
    fills = _quote_fills922(plan,p,q,remaining,settled)
    sales = _consume923(plan,p,q,fills,lots,releases,consumed,remaining)
    used = sum(s.fill.shares for s in sales)
    if not 0<=used<=min(q.available_shares,settled,eligible):
        raise ValueError("MST_924_CAPACITY_CONSERVATION")
    return Quote924(q.observation_id,q.available_shares,settled,eligible,sales,q.available_shares-used)


def first_quote924(plan: SellPlan919) -> Quote924:
    capacity920(plan)
    p = next(p for p in plan.sells.orders.calendar.pools if p.evidence.observations)
    return _quote924(plan,p,p.evidence.observations[0],lots909(plan.buys),
                     {r.key:r for r in plan.releases},{},
                     {c.order.order_id:c.order.shares for c in plan.sells.orders.contenders})

def quotes925(plan: SellPlan919) -> tuple[Quote924,...]:
    if type(plan) is not SellPlan919:
        raise ValueError("MST_925_EXACT_PLAN")
    plan.__post_init__()
    lots = lots909(plan.buys)
    releases = {r.key:r for r in plan.releases}
    remaining = {c.order.order_id:c.order.shares for c in plan.sells.orders.contenders}
    quotes = tuple((p,q) for p in plan.sells.orders.calendar.pools for q in p.evidence.observations)
    if len(quotes)*(len(lots)+len(remaining))>65536:
        raise ValueError("MST_925_BOUNDED_WORK")
    consumed: dict[LotKey909,int] = {}
    return tuple(_quote924(plan,p,q,lots,releases,consumed,remaining) for p,q in quotes)


@dataclass(frozen=True)
class Replay925:
    plan: SellPlan919
    quotes: tuple[Quote924,...]

    def __post_init__(self) -> None:
        if type(self.plan) is not SellPlan919:
            raise ValueError("MST_925_EXACT_PLAN")
        if type(self.quotes) is not tuple or self.quotes!=quotes925(self.plan):
            raise ValueError("MST_925_EXACT_TRACE")


def replay925(plan: SellPlan919) -> Replay925:
    return Replay925(plan,quotes925(plan))

from .synthetic_execution659 import reconcile_order666


@dataclass(frozen=True)
class Order926:
    order_id: str
    state: OrderState666
    fills: tuple[SimulatedFill665,...]


def orders926(replay: Replay925) -> tuple[Order926,...]:
    if type(replay) is not Replay925:
        raise ValueError("MST_926_EXACT_REPLAY")
    replay.__post_init__()
    grouped: dict[str,list[SimulatedFill665]] = {}
    for q in replay.quotes:
        for s in q.sales:
            grouped.setdefault(s.fill.order_id,[]).append(s.fill)
    p = replay.plan.sells
    terminals = {t.order_id:t for t in p.terminals}
    result = []
    for c in p.orders.contenders:
        o = c.order
        fills = tuple(grouped.get(o.order_id,[]))
        state = reconcile_order666(o,fills,p.orders.calendar.cutoff,terminal=terminals.get(o.order_id))
        result.append(Order926(o.order_id,state,fills))
    return tuple(result)

from .synthetic_shared_sale909 import Residual916


def residual927(replay: Replay925) -> tuple[Residual916,...]:
    orders926(replay)
    quantities: dict[LotKey909,int] = {}
    costs: dict[LotKey909,Fraction] = {}
    for q in replay.quotes:
        for sale in q.sales:
            for a in sale.allocations:
                quantities[a.key] = quantities.get(a.key,0)+a.shares
                costs[a.key] = costs.get(a.key,Fraction(0))+a.cost
    result = []
    for lot in lots909(replay.plan.buys):
        n,c = quantities.get(lot.key,0),costs.get(lot.key,Fraction(0))
        shares = lot.acquisition.shares
        if not 0<=n<=shares or c!=lot.cost*Fraction(n,shares):
            raise ValueError("MST_927_LOT_CONSERVATION")
        result.append(Residual916(lot.key,shares,n,shares-n,lot.cost,c,lot.cost-c))
    return tuple(result)

from .synthetic_manifest849 import _digest849


@dataclass(frozen=True)
class Report928:
    digest: str
    requested: int
    filled: int
    remaining: int
    remaining_holdings: int
    residual_cost: Fraction
    realized_pnl: Fraction
    unsettled_proceeds: Fraction
    usable_cash: Fraction

    @property
    def decision(self) -> str:
        return "NO_TRADE"

    @property
    def real_settlement_verified(self) -> bool:
        return False


def report928(replay: Replay925) -> Report928:
    orders = orders926(replay)
    rows = residual927(replay)
    filled = sum(r.state.filled for r in orders)
    remaining = sum(r.state.remaining for r in orders)
    if filled!=sum(q.filled for q in replay.quotes) or filled!=sum(r.sold for r in rows):
        raise ValueError("MST_928_GLOBAL_CONSERVATION")
    proceeds = sum((s.proceeds for q in replay.quotes for s in q.sales),Fraction(0))
    cost = sum((r.realized_cost for r in rows),Fraction(0))
    return Report928(_digest849(asdict(replay)),filled+remaining,filled,remaining,
        sum(r.remaining for r in rows),sum((r.residual_cost for r in rows),Fraction(0)),
        proceeds-cost,proceeds,metrics907(replay.plan.buys).cash)
