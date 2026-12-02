"""§789–798 synthetic closed concurrent cycles; no historical or trade authority."""
from dataclasses import dataclass, asdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
import json
from .synthetic_concurrent_sell769 import ConcurrentRoundTrip777
from .synthetic_experiment709 import SubmissionInventory709
from .synthetic_portfolio_metrics699 import MetricScope699


def submissions789(trip: ConcurrentRoundTrip777) -> SubmissionInventory709:
    if type(trip) is not ConcurrentRoundTrip777:
        raise ValueError("MST_789_EXACT_ROUND_TRIP")
    trip.__post_init__()
    final = trip.sell.final
    scope = MetricScope699(final,"concurrent-cycle",final.as_of)
    orders = (tuple(b.risk.order for b in trip.buy.plan.buys)
              + tuple(r.inventory.schedule.order for r in trip.sell.evidence.plan.results))
    return SubmissionInventory709(scope,"concurrent-submissions",orders,True)
