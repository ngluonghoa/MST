"""Measured Stage-1 conservative coverage floor; never a trading qualification."""
import json
from pathlib import Path
import sys


def gate(doc):
    totals = doc["totals"]
    if doc["meta"]["branch_coverage"] is not True:
        raise ValueError("MST_COVERAGE_BRANCH_NOT_MEASURED")
    lines, statements, branches, arcs = (totals[k] for k in (
        "covered_lines", "num_statements", "covered_branches", "num_branches"))
    if (any(type(x) is not int for x in (lines, statements, branches, arcs))
            or not 0 <= lines <= statements or not 0 <= branches <= arcs
            or statements <= 0 or arcs <= 0):
        raise ValueError("MST_COVERAGE_INVALID_TOTALS")
    # Stage 1 log: 18575/20007 lines; 90% combined rounded to integer.
    # 6386/7882 is the conservative branch lower bound consistent with it.
    if (lines * 20007 < 18575 * statements or branches * 7882 < 6386 * arcs
            or (lines + branches) * 1000 < 895 * (statements + arcs)):
        raise ValueError("MST_COVERAGE_BELOW_MEASURED_FLOOR")
    return {"lines": [lines, statements], "branches": [branches, arcs],
            "combined_percent": 100*(lines+branches)/(statements+arcs),
            "may_release_or_trade": False}


if __name__ == "__main__":
    result = gate(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    print("MST_COVERAGE_FLOOR_PASS " + json.dumps(result, sort_keys=True))
