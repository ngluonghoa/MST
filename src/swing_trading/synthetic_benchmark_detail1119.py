"""Synthetic matched execution archive details; no real-market or trade authority."""
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction
import json

from .synthetic_benchmark_bundle1099 import Review1107
from .synthetic_benchmark_cost1079 import FillCost1079
from .vn_backtest_execution_fixture import VNAction

Key1119 = tuple[str,int,str,str]


def _scope1119(arm: str, cycle: int) -> None:
    if arm not in ("primary","reference") or type(cycle) is not int or cycle < 0:
        raise ValueError("MST_1119_ARM_CYCLE")


@dataclass(frozen=True)
class FillRecord1119:
    arm: str
    cycle: int
    cost: FillCost1079

    def __post_init__(self) -> None:
        _scope1119(self.arm,self.cycle)
        if type(self.cost) is not FillCost1079:
            raise ValueError("MST_1119_TYPED_COST")
        c = self.cost
        if any(type(v) is not Fraction or v < 0 for v in (c.gross,c.commission,c.tax,c.slippage)):
            raise ValueError("MST_1119_EXACT_COSTS")
        if c.fill.action is VNAction.BUY:
            expected = -c.gross-c.commission-c.tax-c.slippage
        elif c.fill.action is VNAction.EXIT_LONG_SELL:
            expected = c.gross-c.commission-c.tax-c.slippage
        else:
            raise ValueError("MST_1119_LONG_ONLY")
        if type(c.cash_delta) is not Fraction or c.cash_delta != expected:
            raise ValueError("MST_1119_EXACT_CASH")

    @property
    def key(self) -> Key1119:
        return self.arm,self.cycle,self.cost.fill.order_id,self.cost.fill.observation_id


def fills1119(review: Review1107) -> tuple[FillRecord1119,...]:
    if type(review) is not Review1107 or review.decision != "NO_TRADE" or review.historical_performance_verified is not False:
        raise ValueError("MST_1119_SYNTHETIC_REVIEW")
    paired = review.views.costs.paired
    rows = tuple(FillRecord1119(arm,i,row) for arm,chain in
                 (("primary",paired.primary),("reference",paired.reference))
                 for i,cycle in enumerate(chain.cycles) for row in cycle.rows)
    if len({r.key for r in rows}) != len(rows):
        raise ValueError("MST_1119_UNIQUE_FILL")
    return tuple(sorted(rows,key=lambda r:r.key))
