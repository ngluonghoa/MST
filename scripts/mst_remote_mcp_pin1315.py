"""Typed detached equality pins for bounded offline caller-owned handles.

Never serialize or log the returned values. No hostile-process, trusted-clock,
transport, secret-erasure or provider-authority claim.
"""
from __future__ import annotations

from dataclasses import fields, is_dataclass
from datetime import datetime, timezone


def offline_pin(value: object, allowed: tuple[type, ...], *,
                allow_tuples: bool = False, depth: int = 0) -> tuple:
    if type(depth) is not int or not 0 <= depth <= 16 or type(allow_tuples) is not bool:
        raise ValueError("OFFLINE_PIN_DENIED")
    if type(allowed) is not tuple or len(allowed) > 64 or any(type(t) is not type for t in allowed):
        raise ValueError("OFFLINE_PIN_DENIED")
    return _pin(value, allowed, allow_tuples, depth, [65536, 1048576])


def _pin(value: object, allowed: tuple[type, ...], allow_tuples: bool,
         depth: int, budget: list[int]) -> tuple:
    budget[0] -= 1
    if depth > 16 or budget[0] < 0:
        raise ValueError("OFFLINE_PIN_DENIED")
    kind = type(value)
    if kind in (str, bytes):
        if len(value) > budget[1]:
            raise ValueError("OFFLINE_PIN_DENIED")
        try:
            budget[1] -= len(value.encode("utf-8")) if kind is str else len(value)
        except UnicodeError:
            raise ValueError("OFFLINE_PIN_DENIED") from None
        if budget[1] < 0:
            raise ValueError("OFFLINE_PIN_DENIED")
        return kind, value
    if kind is int:
        budget[1] -= max(1, (value.bit_length() + 7) // 8)
        if budget[1] < 0:
            raise ValueError("OFFLINE_PIN_DENIED")
        return kind, value
    if value is None or kind is bool:
        return kind, value
    if kind is datetime and isinstance(value, datetime) and value.tzinfo is timezone.utc:
        return kind, value
    if kind is frozenset and isinstance(value, frozenset):
        budget[0] -= len(value)
        if len(value) > 256 or budget[0] < 0 or any(type(v) is not str for v in value):
            raise ValueError("OFFLINE_PIN_DENIED")
        for member in value:
            if len(member) > budget[1]:
                raise ValueError("OFFLINE_PIN_DENIED")
            try:
                budget[1] -= len(member.encode("utf-8"))
            except UnicodeError:
                raise ValueError("OFFLINE_PIN_DENIED") from None
            if budget[1] < 0:
                raise ValueError("OFFLINE_PIN_DENIED")
        return kind, value
    if allow_tuples and kind is tuple and isinstance(value, tuple) and len(value) <= 256:
        return kind, tuple(_pin(v, allowed, True, depth + 1, budget)
                           for v in value)
    if kind not in allowed or not is_dataclass(value) or isinstance(value, type):
        raise ValueError("OFFLINE_PIN_DENIED")
    members = fields(value)
    if len(members) > 256 or len(members) > budget[0]:
        raise ValueError("OFFLINE_PIN_DENIED")
    if hasattr(value, "__dict__") and any(f.init and f.name not in vars(value) for f in members):
        raise ValueError("OFFLINE_PIN_DENIED")
    try:
        return kind, tuple(_pin(getattr(value, f.name), allowed, allow_tuples, depth + 1, budget)
                           for f in members)
    except AttributeError:
        raise ValueError("OFFLINE_PIN_DENIED") from None
