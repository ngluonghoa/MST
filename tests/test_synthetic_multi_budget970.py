import unittest
from dataclasses import replace
from test_synthetic_multi_budget969 import multi969, renamed969
from swing_trading.synthetic_multi_budget969 import validate_ids970


class GlobalIds970Tests(unittest.TestCase):
    def test_cross_book_aliases_fail_closed(self):
        p = multi969()
        validate_ids970(p)
        for flag in ("rename_orders", "rename_alerts", "rename_quotes"):
            b = renamed969(p.books[0], "ZZZ", **{flag: False})
            with self.assertRaises(ValueError):
                validate_ids970(replace(p, books=(p.books[0], b)))
