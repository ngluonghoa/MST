"""§739–748 synthetic multi-session liquidation evidence; never trade authority."""
from dataclasses import dataclass, asdict, replace
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .replay import require_utc
from .synthetic_execution659 import OrderIntent660, Terminal666, Lifecycle666, OrderState666, Liquidity663, SettlementLot668, simulate_settled_sell668, reconcile_order666, _identifier
from .synthetic_multisession729 import SessionEvidence729, _schedule730, _candidates731
from .synthetic_portfolio_sales679 import PortfolioLiquidation685, ShareRelease679, SaleAllocation680, SaleProof681, SaleRecord682, apply_sale686, CashReceipt684, settle_cash687
from .synthetic_portfolio669 import _encode678
from .vn_backtest_execution_fixture import VNAction


@dataclass(frozen=True)
class SellSchedule739:
    initial: PortfolioLiquidation685
    order: OrderIntent660
    cutoff: datetime
    calendar_revision: str
    sessions: tuple[SessionEvidence729, ...]
    complete_fixture_inventory: bool

    def __post_init__(self) -> None:
        require_utc(self.cutoff)
        if type(self.initial) is not PortfolioLiquidation685 or type(self.order) is not OrderIntent660:
            raise ValueError("MST_739_EXACT_INITIAL_AND_ORDER")
        self.initial.__post_init__()
        self.order.__post_init__()
        _sell_order739(self)
        if not _identifier(self.calendar_revision) or self.complete_fixture_inventory is not True:
            raise ValueError("MST_739_DECLARED_CALENDAR_INVENTORY")
        if type(self.sessions) is not tuple or len(self.sessions) > 4096:
            raise ValueError("MST_739_BOUNDED_SESSIONS")
        _schedule730(self.order,self.cutoff,self.calendar_revision,self.sessions)


def _sell_order739(schedule: SellSchedule739) -> None:
    state,order = schedule.initial,schedule.order
    if order.action is not VNAction.EXIT_LONG_SELL or order.plan.strategy is not state.base.config.strategy:
        raise ValueError("MST_739_ISOLATED_SELL_SCOPE")
    if not state.as_of <= order.submitted_utc <= schedule.cutoff:
        raise ValueError("MST_739_CAUSAL_ORDER")
    if order.order_id in state.base.order_ids or order.alert_id in state.base.alert_ids:
        raise ValueError("MST_739_REUSED_BUY_ID")
    if any(order.order_id == s.proof.order.order_id or order.alert_id == s.proof.order.alert_id for s in state.sales):
        raise ValueError("MST_739_REUSED_SALE_ID")


@dataclass(frozen=True)
class ReleaseInventory740:
    schedule: SellSchedule739
    releases: tuple[ShareRelease679, ...]

    def __post_init__(self) -> None:
        if type(self.schedule) is not SellSchedule739:
            raise ValueError("MST_740_EXACT_SELL_SCHEDULE")
        self.schedule.__post_init__()
        if type(self.releases) is not tuple or len(self.releases) > 4096:
            raise ValueError("MST_740_BOUNDED_RELEASES")
        _releases740(self)


def _releases740(inventory: ReleaseInventory740) -> None:
    state,order = inventory.schedule.initial,inventory.schedule.order
    expected = {l.proof.fill.observation_id:l for l in state.base.lots
                if (l.proof.fill.instrument_id,l.proof.fill.venue,l.proof.fill.strategy) ==
                (order.instrument_id,order.venue,order.plan.strategy)}
    actual = {}
    for r in inventory.releases:
        if type(r) is not ShareRelease679:
            raise ValueError("MST_740_TYPED_RELEASE")
        r.__post_init__()
        key = r.lot.proof.fill.observation_id
        if key in actual or r.known_utc > order.submitted_utc:
            raise ValueError("MST_740_UNIQUE_PRE_SUBMISSION_RELEASE_EVIDENCE")
        actual[key] = r.lot
    if actual != expected:
        raise ValueError("MST_740_EXACT_RELEVANT_LOTS")
    prior = {r.lot.proof.fill.observation_id:r for s in state.sales for r in s.releases}
    if any(r.lot.proof.fill.observation_id in prior and prior[r.lot.proof.fill.observation_id] != r for r in inventory.releases):
        raise ValueError("MST_740_CONFLICTING_RELEASE_REVISION")


def sell_candidates741(inventory: ReleaseInventory740) -> tuple[Liquidity663, ...]:
    if type(inventory) is not ReleaseInventory740:
        raise ValueError("MST_741_EXACT_RELEASE_INVENTORY")
    inventory.__post_init__()
    s = inventory.schedule
    return tuple(q for _,q in _candidates731(s.order,s.sessions))


def snapshots742(inventory: ReleaseInventory740, state: PortfolioLiquidation685,
                 cutoff: datetime) -> tuple[SettlementLot668, ...]:
    require_utc(cutoff)
    if type(inventory) is not ReleaseInventory740 or type(state) is not PortfolioLiquidation685:
        raise ValueError("MST_742_EXACT_INVENTORY_STATE")
    initial = inventory.schedule.initial
    if state.base != initial.base or state.sales[:len(initial.sales)] != initial.sales or state.receipts != initial.receipts:
        raise ValueError("MST_742_FROZEN_PORTFOLIO_HISTORY")
    if not state.as_of <= cutoff <= inventory.schedule.cutoff:
        raise ValueError("MST_742_CAUSAL_SNAPSHOT_CLOCK")
    state.__post_init__()
    consumed: dict[str,int] = {}
    for sale in state.sales:
        for a in sale.allocations:
            consumed[a.acquisition_id] = consumed.get(a.acquisition_id,0)+a.shares
    return tuple(r.snapshot(consumed.get(r.lot.proof.fill.observation_id,0),cutoff)
                 for r in inventory.releases)


def _allocate743(releases: tuple[ShareRelease679,...], snapshots: tuple[SettlementLot668,...],
                 session_index: int, quantity: int) -> tuple[SaleAllocation680,...]:
    by_id = {s.acquisition.observation_id:s for s in snapshots}
    ordered = sorted(releases,key=lambda r:(r.lot.proof.fill.event_utc,r.lot.proof.fill.observation_id))
    allocations = []
    remaining = quantity
    for r in ordered:
        snap = by_id[r.lot.proof.fill.observation_id]
        if r.release_session > session_index:
            continue
        take = min(remaining,snap.acquisition.shares-snap.consumed_shares)
        if take:
            allocations.append(SaleAllocation680(r,take))
            remaining -= take
        if not remaining:
            break
    if remaining:
        raise ValueError("MST_743_INSUFFICIENT_SETTLED_ALLOCATION")
    return tuple(allocations)


def sale_record743(inventory: ReleaseInventory740, state: PortfolioLiquidation685,
                   evidence: SessionEvidence729, q: Liquidity663, remaining: int) -> SaleRecord682 | None:
    if type(inventory) is not ReleaseInventory740:
        raise ValueError("MST_743_EXACT_INVENTORY")
    schedule = inventory.schedule
    if (evidence,q) not in _candidates731(schedule.order,schedule.sessions):
        raise ValueError("MST_743_EXACT_CAUSAL_CANDIDATE")
    snapshots = snapshots742(inventory,state,q.event_utc)
    fill = simulate_settled_sell668(schedule.order,evidence.terms,evidence.session,
                                   snapshots,(q,),q.event_utc,remaining=remaining,complete_inventory=True)
    if fill is None:
        return None
    proof = SaleProof681(schedule.order,evidence.terms,evidence.session,snapshots,(q,),
                         q.event_utc,remaining,True,fill)
    allocations = _allocate743(inventory.releases,snapshots,q.session_index,fill.shares)
    return SaleRecord682(proof,allocations,inventory.releases)


def replay_sales744(inventory: ReleaseInventory740, *, before: datetime | None = None) -> tuple[tuple[SaleRecord682,...],PortfolioLiquidation685]:
    if type(inventory) is not ReleaseInventory740:
        raise ValueError("MST_744_EXACT_RELEASE_INVENTORY")
    inventory.__post_init__()
    schedule = inventory.schedule
    if before is not None:
        require_utc(before)
        if not schedule.order.submitted_utc <= before <= schedule.cutoff:
            raise ValueError("MST_744_EXACT_STOP_CLOCK")
    state = schedule.initial
    records = []
    remaining = schedule.order.shares
    for e,q in _candidates731(schedule.order,schedule.sessions):
        if not remaining or (before is not None and q.event_utc >= before):
            break
        record = sale_record743(inventory,state,e,q,remaining)
        if record is not None:
            state = apply_sale686(state,record)
            records.append(record)
            remaining -= record.proof.fill.shares
    return tuple(records),state


def _sell_terminal745(schedule: SellSchedule739, terminal: Terminal666 | None) -> datetime | None:
    if terminal is None:
        return None
    if type(terminal) is not Terminal666:
        raise ValueError("MST_745_EXACT_TERMINAL")
    terminal.__post_init__()
    if terminal.order_id != schedule.order.order_id or terminal.known_utc > schedule.cutoff:
        raise ValueError("MST_745_CAUSAL_TERMINAL_SCOPE")
    if not schedule.order.submitted_utc <= terminal.event_utc < schedule.order.expires_utc:
        raise ValueError("MST_745_TERMINAL_OUTSIDE_ORDER")
    return terminal.event_utc


def resolve_sell745(inventory: ReleaseInventory740, terminal: Terminal666 | None = None) -> tuple[tuple[SaleRecord682,...],OrderState666,PortfolioLiquidation685]:
    if type(inventory) is not ReleaseInventory740:
        raise ValueError("MST_745_EXACT_INVENTORY")
    schedule = inventory.schedule
    records,liquidation = replay_sales744(inventory,before=_sell_terminal745(schedule,terminal))
    result = reconcile_order666(schedule.order,tuple(s.proof.fill for s in records),schedule.cutoff,terminal=terminal)
    return records,result,replace(liquidation,as_of=schedule.cutoff)


@dataclass(frozen=True)
class SellResult746:
    inventory: ReleaseInventory740
    terminal: Terminal666 | None
    records: tuple[SaleRecord682,...]
    order_state: OrderState666
    liquidation: PortfolioLiquidation685

    def __post_init__(self) -> None:
        records,state,liquidation = resolve_sell745(self.inventory,self.terminal)
        if type(self.records) is not tuple or self.records != records:
            raise ValueError("MST_746_EXACT_REPLAYED_RECORDS")
        if type(self.order_state) is not OrderState666 or self.order_state != state:
            raise ValueError("MST_746_EXACT_LIFECYCLE")
        if type(self.liquidation) is not PortfolioLiquidation685 or self.liquidation != liquidation:
            raise ValueError("MST_746_EXACT_LIQUIDATION")


def multi_sell746(inventory: ReleaseInventory740, terminal: Terminal666 | None = None) -> SellResult746:
    records,state,liquidation = resolve_sell745(inventory,terminal)
    return SellResult746(inventory,terminal,records,state,liquidation)


@dataclass(frozen=True)
class SellReport747:
    filled_shares: int
    remaining_shares: int
    state: Lifecycle666
    net_proceeds: Fraction
    cost_basis: Fraction
    net_pnl: Fraction
    released_risk: Fraction
    pending_cash_increase: Fraction
    available_cash: Fraction
    digest: str
    scope: str = "SYNTHETIC_ISOLATED_SELL_DECLARED_SESSION_INVENTORY"
    validated_backtest: bool = False
    decision: str = "NO_TRADE"


def sell_report747(result: SellResult746) -> SellReport747:
    if type(result) is not SellResult746:
        raise ValueError("MST_747_EXACT_RESULT")
    result.__post_init__()
    initial = result.inventory.schedule.initial
    proceeds = sum((s.proceeds for s in result.records),Fraction(0))
    cost = sum((s.cost_basis for s in result.records),Fraction(0))
    risk = sum((s.risk_released for s in result.records),Fraction(0))
    pending = result.liquidation.pending_proceeds-initial.pending_proceeds
    encoded = json.dumps(asdict(result),default=_encode678,sort_keys=True,separators=(",",":"))
    return SellReport747(result.order_state.filled,result.order_state.remaining,result.order_state.state,
                         proceeds,cost,proceeds-cost,risk,pending,result.liquidation.available_cash,
                         sha256(encoded.encode("utf-8")).hexdigest())


def settle_all748(result: SellResult746, receipts: tuple[CashReceipt684,...]) -> PortfolioLiquidation685:
    if type(result) is not SellResult746:
        raise ValueError("MST_748_EXACT_SELL_RESULT")
    result.__post_init__()
    if type(receipts) is not tuple or len(receipts) != len(result.records):
        raise ValueError("MST_748_COMPLETE_NEW_RECEIPT_INVENTORY")
    expected = {s.proof.fill.observation_id:s for s in result.records}
    state = result.liquidation
    for receipt in receipts:
        if type(receipt) is not CashReceipt684:
            raise ValueError("MST_748_TYPED_CASH_RECEIPT")
        receipt.terms.__post_init__()
        receipt.__post_init__()
        sale = receipt.terms.sale
        if expected.pop(sale.proof.fill.observation_id,None) != sale:
            raise ValueError("MST_748_EXACT_NEW_SALE_RECEIPT")
        state = settle_cash687(state,receipt)
    return state
