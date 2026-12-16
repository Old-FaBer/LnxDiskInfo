import tempfile
import unittest
from pathlib import Path

from telemetry import cpu_sample, utilization, memory, fans


class TelemetryTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_cpu(self):
        (self.root / "stat").write_text("cpu  10 5 5 60 10 5 5 0 7 3\ncpu0 12 0 0 32")
        sample = cpu_sample(self.root)
        self.assertEqual(sample, (100, 70))
        self.assertIsNone(utilization(None, sample))
        self.assertIsNone(utilization(sample, sample))
        self.assertEqual(utilization(sample, (200, 145)), 25)
        self.assertIsNone(utilization(sample, (10, 4)))

    def test_ram(self):
        self.assertIsNone(memory(self.root))
        (self.root / "meminfo").write_text("MemTotal: 400 kB\nMemFree: 20 kB\nMemAvailable: 100 kB")
        self.assertEqual(memory(self.root), 75)

    def test_fans(self):
        chip = self.root / "hwmon0"
        chip.mkdir()
        self.assertEqual(fans(self.root), [])
        for name, value in {"name": "board", "fan1_label": "CPU", "fan1_input": "1250",
                            "fan2_input": "0", "fan3_input": "unknown", "fan4_input": "9999",
                            "fan4_fault": "1"}.items():
            (chip / name).write_text(value + "\n")
        self.assertEqual(fans(self.root), [("board · CPU", 1250), ("board · fan2", 0)])
