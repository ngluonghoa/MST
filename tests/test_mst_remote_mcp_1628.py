import unittest
from dataclasses import dataclass
from scripts.mst_remote_mcp_pin1315 import offline_pin
class DefaultFieldPinTests(unittest.TestCase):
    def test_missing_instance_default(self):
        @dataclass(frozen=True)
        class Handle:
            enabled: bool = False
        handle = Handle()
        self.assertEqual(offline_pin(handle, (Handle,))[1], ((bool, False),))
        object.__delattr__(handle, "enabled")
        with self.assertRaisesRegex(ValueError, "OFFLINE_PIN_DENIED"):
            offline_pin(handle, (Handle,))
