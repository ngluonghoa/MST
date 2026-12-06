"""Pure committed-tree mode decisions; corruption never becomes fallback."""
import unittest
from scripts.mst_ci_v2_mode import choose, PATH, OLD, NEW, SOURCE


class ModeSelectionTests(unittest.TestCase):
    def setUp(self):
        self.pins = {PATH: OLD, "tests/test_other.py": "a"*40}
        self.tree = {PATH: ("100644", "blob", NEW),
                     "tests/test_other.py": ("100644", "blob", "a"*40)}

    def test_exact_qualified_inputs(self):
        self.assertEqual(choose(SOURCE, self.pins, self.tree)["mode"], "hybrid")
        self.assertEqual(self.pins[PATH], OLD)

    def test_source_evolution_uses_full_rolling(self):
        r = choose("b"*40, self.pins, self.tree)
        self.assertEqual((r["mode"], r["reason"]), ("rolling", "COMMITTED_SOURCE_EVOLUTION"))

    def test_committed_fixture_change_or_removal(self):
        for replacement in (None, ("100644", "blob", "c"*40)):
            with self.subTest(replacement=replacement):
                t = dict(self.tree)
                if replacement is None:
                    del t[PATH]
                else:
                    t[PATH] = replacement
                r = choose(SOURCE, self.pins, t)
                self.assertEqual((r["mode"], r["reason"], r["fixture_drift"]),
                                 ("rolling", "COMMITTED_FIXTURE_EVOLUTION", [PATH]))

    def test_new_module_is_not_a_fixture_drift(self):
        t = {**self.tree, "tests/test_new.py": ("100644", "blob", "d"*40)}
        self.assertEqual(choose(SOURCE, self.pins, t)["mode"], "hybrid")

    def test_bad_pin_never_falls_back_even_when_source_changed(self):
        for pins in ({PATH: NEW}, {**self.pins, "tests/../outside": "a"*40},
                     {**self.pins, "tests/test_bad.py": "not-a-sha"}):
            with self.subTest(pins=pins), self.assertRaises(ValueError):
                choose("b"*40, pins, self.tree)

    def test_bad_tree_entry_never_falls_back(self):
        for entry in (("120000", "blob", NEW), ("100644", "tree", NEW),
                      ("100644", "blob", "bad"), ["100644", "blob", NEW]):
            with self.subTest(entry=entry), self.assertRaisesRegex(ValueError, "MODE_TREE_ENTRY"):
                choose("b"*40, self.pins, {**self.tree, PATH: entry})

    def test_bad_source_identity_rejected(self):
        with self.assertRaisesRegex(ValueError, "MODE_SOURCE_ID"):
            choose("bad", self.pins, self.tree)
