"""§628 reconcile aggregate exposure against original portfolio risk arithmetic and caps; fictional evidence only."""
from dataclasses import replace
from decimal import Decimal as D
import unittest
from unittest.mock import patch
from swing_trading.position_risk596 import _exposure598, _portfolio_proof598
from test_aggregate_boundary626 import fixture626

class AggregateArithmetic628Tests(unittest.TestCase):
    def test_original_portfolio_arithmetic_reconciled(self):
        d,p,req,e,b=fixture626()
        proof=_portfolio_proof598(e)
        self.assertIsNotNone(proof)
        self.assertIsNotNone(_exposure598(e,b))
        for changed in (replace(proof,total_risk=proof.total_risk+D(1)),
                        replace(proof,cash_required=p.portfolio.available_cash+D(1)),
                        replace(proof,state="BLOCKED")):
            with patch("swing_trading.position_risk596._portfolio_proof598",return_value=changed):
                self.assertIsNone(_exposure598(e,b))
