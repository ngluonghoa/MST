"""CPU-aware execution preserves the exact lane inventory and fail-closed results."""
import unittest
from scripts.mst_ci_v2_dispatch import execution_width, execute_lanes, verify_execution


class CPUDispatchTests(unittest.TestCase):
    def test_capacity(self):
        for cap, width in ((None, 1), (0, 1), (1, 1), (2, 2), (8, 2)):
            with self.subTest(cap=cap):
                self.assertEqual(execution_width(2, {"capacity": cap}), width)
                self.assertEqual(execution_width(1, {"capacity": cap}), 1)
        for cap in (True, -1, 1.5, "2"):
            with self.assertRaisesRegex(ValueError, "DISPATCH_CPU"):
                execution_width(2, {"capacity": cap})

    def test_serial_parallel_and_no_retry(self):
        for width, expected in ((1, [("start", 4), ("wait", 4), ("start", 5), ("wait", 5)]),
                                (2, [("start", 4), ("start", 5), ("wait", 4), ("wait", 5)])):
            events = []
            class Process:
                def __init__(self, lane):
                    self.lane = lane
                    events.append(("start", lane))
                def wait(self):
                    events.append(("wait", self.lane))
                    return 0
            execute_lanes(range(4, 6), width, Process)
            self.assertEqual(events, expected)
        events = []
        class Failed:
            def __init__(self, lane):
                events.append(lane)
            def wait(self):
                return 1
        with self.assertRaisesRegex(ValueError, "WORKER_EXIT"):
            execute_lanes(range(4, 6), 1, Failed)
        self.assertEqual(events, [4])

    def test_receipt_recomputes_width(self):
        for cap, width in ((None, 1), (0, 1), (1, 1), (2, 2)):
            receipt = {"cpu_evidence": {"capacity": cap}, "cpu_capacity": cap,
                       "execution_workers": width}
            self.assertEqual(verify_execution(2, receipt), width)
            for change in ({"execution_workers": 3-width}, {"execution_workers": True},
                           {"cpu_capacity": 7}):
                with self.assertRaisesRegex(ValueError, "OUTER_CPU_EVIDENCE"):
                    verify_execution(2, {**receipt, **change})
            with self.assertRaisesRegex(ValueError, "OUTER_CPU_EVIDENCE"):
                verify_execution(2, {k:v for k,v in receipt.items() if k != "execution_workers"})
