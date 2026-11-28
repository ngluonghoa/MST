import unittest
from scripts.mst_coverage_gate import gate


def fixture(lines=18575, branches=6386):
    return {"meta": {"branch_coverage": True}, "totals": {
        "covered_lines": lines, "num_statements": 20007,
        "covered_branches": branches, "num_branches": 7882}}


class CoverageGateTests(unittest.TestCase):
    def test_measured_lower_bound(self):
        self.assertFalse(gate(fixture())["may_release_or_trade"])

    def test_line_or_branch_regression_rejected(self):
        for doc in (fixture(lines=18574), fixture(branches=6385)):
            with self.assertRaisesRegex(ValueError, "BELOW_MEASURED_FLOOR"):
                gate(doc)

    def test_unmeasured_or_invalid_totals_rejected(self):
        d = fixture()
        d["meta"]["branch_coverage"] = False
        with self.assertRaises(ValueError):
            gate(d)
        d = fixture()
        d["totals"]["num_branches"] = 0
        with self.assertRaises(ValueError):
            gate(d)
