"""Candidate-only exact relocation of QA, with no new runner or QA omission."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "docs/MST_CI_V2_FOUNDATION_ROUTING_CANDIDATE.yml"
CANDIDATE = ROOT / "docs/MST_CI_V2_QA_REUSE_CANDIDATE.yml"
STEPS = (
    "      - name: Require pinned Hypothesis and run reproducible synthetic property and fuzz suites\n"
    "        run: |\n"
    "          python -m scripts.mst_ci_suites\n"
    "      - name: Compile Python\n"
    "        run: python -m compileall -q src tests\n"
)


class QAReuseCandidateTests(unittest.TestCase):
    def test_exact_relocation_no_other_change(self):
        base = BASE.read_text()
        old = "  unittest:\n    needs: [mode-preflight, regression-shard]\n"
        new = "  unittest:\n    needs: [mode-preflight, regression-shard, wheel-build]\n"
        boundary = "\n  engineering-contracts:"
        for marker in (old, STEPS, boundary):
            self.assertEqual(base.count(marker), 1)
        expected = base.replace(old, new, 1).replace(STEPS, "", 1)
        expected = expected.replace(boundary, STEPS + boundary, 1)
        self.assertEqual(CANDIDATE.read_text(), expected)

    def test_qa_runs_on_both_python_versions_and_blocks_aggregate(self):
        content = CANDIDATE.read_text()
        wheel = content.split("\n  wheel-build:\n", 1)[1].split("\n  engineering-contracts:", 1)[0]
        agg = content.split("\n  unittest:\n", 1)[1].split("\n  wheel-build:", 1)[0]
        self.assertIn('python-version: ["3.11", "3.12"]', wheel)
        self.assertIn("needs: [mode-preflight, regression-shard, wheel-build]", agg)
        self.assertIn(STEPS, wheel)
        self.assertNotIn(STEPS, agg)
        self.assertNotIn("continue-on-error", wheel)
        self.assertEqual(content.count("python -m scripts.mst_ci_suites"), 1)
        self.assertEqual(content.count("python -m compileall -q src tests"), 1)
        self.assertGreater(wheel.index(STEPS), wheel.index("name: mst-ci-wheel-"))
