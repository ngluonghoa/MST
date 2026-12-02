"""§779–788 synthetic concurrent round-trip equity; no release or trade authority."""
from dataclasses import dataclass
from datetime import datetime
from .synthetic_concurrent_sell769 import ConcurrentRoundTrip777
from .synthetic_timeline719 import TimelineState725


def roundtrip_states779(trip: ConcurrentRoundTrip777) -> tuple[TimelineState725, ...]:
    if type(trip) is not ConcurrentRoundTrip777:
        raise ValueError("MST_779_EXACT_ROUND_TRIP")
    trip.__post_init__()
    states: tuple[TimelineState725, ...] = (
        *trip.buy.states, trip.buy.final, *trip.sell.states, trip.sell.final)
    if len(states) > 32768:
        raise ValueError("MST_779_BOUNDED_TRANSITIONS")
    if any(a.as_of > b.as_of for a,b in zip(states,states[1:])):
        raise ValueError("MST_779_CAUSAL_TRANSITIONS")
    return states
