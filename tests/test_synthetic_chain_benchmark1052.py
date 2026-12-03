import unittest
from test_synthetic_chain_benchmark1050 import study1050
from swing_trading.synthetic_chain_benchmark1049 import matched1052, _markets1052, _equal1052


class MatchedMarket1052Tests(unittest.TestCase):
    def test_all_book_sessions_and_dated_terms_must_match(self):
        s = study1050()
        self.assertEqual(len(matched1052(s)), len(s.primary.cycles))
        calendars = _markets1052(s.primary.cycles[0])
        _equal1052(calendars, calendars)
        with self.assertRaisesRegex(ValueError, "MST_1052_EXACT_MARKET_AND_COST_EVIDENCE"):
            _equal1052(calendars, calendars[:-1])
        with self.assertRaises(ValueError):
            _equal1052(calendars, _markets1052(s.primary.cycles[1]))
