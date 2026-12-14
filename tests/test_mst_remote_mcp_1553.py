import unittest
from dataclasses import dataclass
from scripts.mst_remote_mcp_pin1315 import offline_pin

@dataclass(frozen=True)
class Fixture:
    value: str

class IncompletePinFieldTests(unittest.TestCase):
    def test_missing_field_is_redacted_denial(self):
        self.assertEqual(offline_pin(Fixture("x"),(Fixture,)),(Fixture,((str,"x"),)))
        with self.assertRaisesRegex(ValueError,"^OFFLINE_PIN_DENIED$"):
            offline_pin(object.__new__(Fixture),(Fixture,))
