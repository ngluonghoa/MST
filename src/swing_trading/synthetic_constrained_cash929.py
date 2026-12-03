"""Synthetic constrained-sale settlement and causal cost accounting; no trade authority."""
from dataclasses import asdict, dataclass
from datetime import datetime
from fractions import Fraction

from .replay import require_utc
from .synthetic_settled919 import Replay925, report928
from .synthetic_shared_sale909 import LotKey909, Sale914, Receipt917, Residual916, _receipt917, lots909
from .synthetic_shared_budget899 import metrics907
from .synthetic_manifest849 import _digest849


def sales929(replay: Replay925) -> tuple[Sale914,...]:
    if type(replay) is not Replay925:
        raise ValueError("MST_929_EXACT_REPLAY")
    replay.__post_init__()
    rows = tuple(s for q in replay.quotes for s in q.sales)
    keys = tuple((s.fill.order_id,s.fill.observation_id) for s in rows)
    if len(keys)!=len(set(keys)):
        raise ValueError("MST_929_DUPLICATE_SALE")
    return rows
