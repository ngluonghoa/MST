"""Fail-closed inventory and execution of the mandatory property/fuzz suites."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / "tests"
PROPERTIES = (
    "test_clock_prefix_and_boundary", "test_independent_eligibility_oracle",
    "test_price_translation", "test_reject_invalid_geometry",
)
FUZZ = ("test_malformed_candle_corpus", "test_stateful_replay_against_integer_model")
SEEDS = (61301, 61302, 61303, 61304, 61305, 61306, 61307, 61308)


def check_inventory(prop, fuzz):
    profile = prop.PROFILE
    if (profile.max_examples != 128 or profile.derandomize is not True or
            profile.database is not None or profile.deadline is not None):
        raise ValueError("MST_PROPERTY_PROFILE_DRIFT")
    if fuzz.SEEDS != SEEDS or fuzz.STEPS != 32:
        raise ValueError("MST_FUZZ_BUDGET_DRIFT")
    loader = unittest.TestLoader()
    groups = ((prop.MSTCIProperties, PROPERTIES), (fuzz.MSTCIFuzz, FUZZ))
    suite = unittest.TestSuite()
    for cls, names in groups:
        if tuple(loader.getTestCaseNames(cls)) != names:
            raise ValueError("MST_QUALITY_TEST_INVENTORY_DRIFT")
        suite.addTests(loader.loadTestsFromTestCase(cls))
    if suite.countTestCases() != 6:
        raise ValueError("MST_QUALITY_TEST_COUNT_DRIFT")
    return suite


def main():
    sys.path.insert(0, str(TESTS))
    import test_mst_ci_properties as prop
    import test_mst_ci_fuzz as fuzz
    for mod in (prop, fuzz):
        path = Path(mod.__file__)
        if path.is_symlink() or path.resolve().parent != TESTS:
            raise ValueError("MST_QUALITY_TEST_SOURCE_DRIFT")
    result = unittest.TextTestRunner(verbosity=2).run(check_inventory(prop, fuzz))
    if (not result.wasSuccessful() or result.testsRun != 6 or result.skipped or
            result.expectedFailures or result.unexpectedSuccesses):
        raise RuntimeError("MST_QUALITY_TEST_EXECUTION_INCOMPLETE")
    print("MST_PROPERTY_FUZZ_PASS " + json.dumps({
        "properties": 4, "max_examples": 128, "fuzz_methods": 2,
        "seeds": list(SEEDS), "steps_per_seed": 32,
        "stateful_operations": 256, "malformed_cases": 256,
        "synthetic_only": True, "coverage_guided": False,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
