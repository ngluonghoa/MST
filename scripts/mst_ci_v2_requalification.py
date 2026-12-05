"""Explicit candidate-only requalification; historical pins remain immutable."""
from __future__ import annotations

BASE = "134149d93763068cd806da147cce241658cb5c4f"
PATH = "tests/test_mst_cep002_hosted.py"
OLD = "4c3324829ab2d7d2745c2ead63f31033af47d985"
NEW = "e4dab330a89c7d66f2c6699ef3ef63f87ac4c1e1"
SOURCE = "cfbef1f7404573df87e8bd96dd55a13f0e8f6cf3"


def qualification_pins(pins, *, requested, source_tree, git):
    """A specific reviewed test change requires fresh paired evidence, not acceptance.

    Default path preserves the original strict pins. Explicit candidate mode
    verifies exact ancestry, source and changed fixture, then checks ALL pins
    through the existing fixture_guard. No other substitution is permitted.
    """
    if requested is None:
        return dict(pins)
    if requested != BASE or source_tree != SOURCE or pins.get(PATH) != OLD:
        raise ValueError("REQUALIFICATION_IDENTITY")
    if git("merge-base", BASE, "HEAD") != BASE:
        raise ValueError("REQUALIFICATION_ANCESTRY")
    if git("rev-parse", "HEAD:" + PATH) != NEW:
        raise ValueError("REQUALIFICATION_BLOB")
    return {**pins, PATH: NEW}
