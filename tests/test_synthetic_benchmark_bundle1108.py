import unittest
from dataclasses import replace
from unittest.mock import patch
from test_synthetic_benchmark_bundle1099 import input1099
from test_synthetic_benchmark_bundle1107 import review_fixture1107
from swing_trading.synthetic_benchmark_bundle1099 import verify1108


class VerifyReview1108Tests(unittest.TestCase):
    def test_exact_independent_boundary_and_tamper_refusal(self):
        i,r = input1099(),review_fixture1107()
        with self.assertRaisesRegex(ValueError,"EXACT_REVIEW_TYPE"):
            verify1108(i,None)
        with self.assertRaisesRegex(ValueError,"EXACT_INPUT_DIGEST"):
            verify1108(i,replace(r,input_digest="0"*64))
        with patch("swing_trading.synthetic_benchmark_bundle1099.review1107",return_value=r) as rebuild:
            self.assertIs(verify1108(i,r),r)
            rebuild.assert_called_once_with(i)
            with self.assertRaisesRegex(ValueError,"EXACT_REBUILT_REVIEW"):
                verify1108(i,replace(r,decision="TRADE"))
