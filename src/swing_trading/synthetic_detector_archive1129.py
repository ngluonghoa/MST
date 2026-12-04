"""Manifest-bound synthetic detector diagnostics; never provider or trade authority."""
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
import json
from typing import Callable, cast

from .detector_event_validation639 import EventCohort642, cohort642
from .unified_mode459 import _typed


def cohort1129(supplied: EventCohort642) -> EventCohort642:
    if type(supplied) is not EventCohort642:
        raise ValueError("MST_1129_TYPED_COHORT")
    supplied.scope.__post_init__()
    supplied.protocol.__post_init__()
    for row in (*supplied.events,*supplied.labels,*supplied.coverage):
        row.__post_init__()
    expected = cohort642(supplied.scope,supplied.protocol,supplied.as_of,
                         events=supplied.events,labels=supplied.labels,windows=supplied.coverage)
    if expected!=supplied:
        raise ValueError("MST_1129_REBUILT_SCORABLE_INVENTORY")
    return expected

from .detector_phase_validation649 import PhaseInventory651, phase_inventory651, phase_history652


def phase1130(supplied: PhaseInventory651) -> PhaseInventory651:
    if type(supplied) is not PhaseInventory651:
        raise ValueError("MST_1130_TYPED_PHASE_INVENTORY")
    supplied.plan.__post_init__()
    for r in (*supplied.records,*supplied.coverage):
        r.__post_init__()
    expected = phase_inventory651(supplied.plan,supplied.records,windows=supplied.coverage)
    if expected!=supplied:
        raise ValueError("MST_1130_REBUILT_PHASE_INVENTORY")
    phase_history652(expected)
    return expected
