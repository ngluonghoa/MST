import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_dnse1229 import QualificationDenied, registered_token_policy
from test_mst_remote_mcp_1235 import registered

class DnseWireIdentityTests(unittest.TestCase):
    def test_coercive_wire_and_nested_binding_denied(self):
        class Text(str):
            pass
        q,i,b=registered()
        corrupt_binding = replace(i.binding)
        object.__setattr__(corrupt_binding,"policy",None)
        for bad in (replace(i,endpoint=Text(i.endpoint)),replace(i,body=bytearray(i.body)),
                    replace(i,binding=corrupt_binding)):
            with self.assertRaisesRegex(QualificationDenied,"DNSE_REGISTRATION_BINDING_DENIED"):
                registered_token_policy(q,bad,201,"application/json",b,requested_scopes="read",allow_refresh=True)
        self.assertTrue(registered_token_policy(q,i,201,"application/json",b,requested_scopes="read",allow_refresh=True).allow_refresh)
