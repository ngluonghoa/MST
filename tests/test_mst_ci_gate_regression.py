"""Fail closed on incomplete mypy output and quality suite inventory drift."""
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import mst_ci_quality, mst_ci_suites
import test_mst_ci_properties as prop
import test_mst_ci_fuzz as fuzz


class MSTCIGateRegression(unittest.TestCase):
    def test_mypy_preserves_diagnostic_multiplicity(self):
        out = "src/swing_trading/example.py:8: error: X [arg-type]\n"
        with patch.object(mst_ci_quality, "run", return_value=SimpleNamespace(
                returncode=1, stdout=out + out.replace(":8:", ":9:"), stderr="")) as run:
            errors = mst_ci_quality.strict_errors(Path("."))
        self.assertEqual(list(errors.values()), [2])
        self.assertIn("--strict", run.call_args.args[0])
        self.assertIn("--no-incremental", run.call_args.args[0])

    def test_mypy_fails_closed_on_infrastructure_and_unparsed_output(self):
        for ret, out, err in ((1, "", ""), (2, "", ""), (0, "", "warning"),
                              (1, "src/module.py: error: X\n", ""),
                              (0, "unexpected tool output", "")):
            with self.subTest(ret=ret, out=out, err=err):
                with patch.object(mst_ci_quality, "run", return_value=SimpleNamespace(
                        returncode=ret, stdout=out, stderr=err)):
                    with self.assertRaises(RuntimeError):
                        mst_ci_quality.strict_errors(Path("."))

    def test_exact_inventory_and_fuzz_budget(self):
        self.assertEqual(mst_ci_suites.check_inventory(prop, fuzz).countTestCases(), 6)
        with patch.object(fuzz, "STEPS", 1):
            with self.assertRaisesRegex(ValueError, "FUZZ_BUDGET"):
                mst_ci_suites.check_inventory(prop, fuzz)
        with patch.object(mst_ci_suites, "PROPERTIES", ()):
            with self.assertRaisesRegex(ValueError, "INVENTORY"):
                mst_ci_suites.check_inventory(prop, fuzz)
        profile = SimpleNamespace(max_examples=1, derandomize=True, database=None, deadline=None)
        with patch.object(prop, "PROFILE", profile):
            with self.assertRaisesRegex(ValueError, "PROFILE"):
                mst_ci_suites.check_inventory(prop, fuzz)
