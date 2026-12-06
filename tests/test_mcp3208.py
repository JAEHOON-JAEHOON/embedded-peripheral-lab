import unittest

from embedded_peripherals.mcp3208 import Mcp3208
from tests.support import RecordingTransport


class Mcp3208Tests(unittest.TestCase):
    def test_commands_for_all_single_ended_channels(self):
        transport = RecordingTransport(bytes.fromhex("FF F5 AB"))
        adc = Mcp3208(transport, reference_volts=3.3)

        for channel in range(8):
            self.assertEqual(adc.read_raw(channel), 0x5AB)

        commands = ["060000", "064000", "068000", "06C000",
                    "070000", "074000", "078000", "07C000"]
        self.assertEqual(transport.calls, [
            (bytes.fromhex(command), 0, 250_000) for command in commands
        ])

    def test_voltage_scale_at_zero_midpoint_and_last_code(self):
        for reply, expected in [("00 00 00", 0.0), ("00 08 00", 1.65),
                                ("00 0F FF", 3.3 - 3.3 / 4096)]:
            with self.subTest(reply=reply):
                transport = RecordingTransport(bytes.fromhex(reply))
                adc = Mcp3208(transport, reference_volts=3.3)
                self.assertAlmostEqual(adc.read_voltage(5), expected)
                self.assertEqual(len(transport.calls), 1)

    def test_invalid_channels_never_reach_backend(self):
        transport = RecordingTransport(bytes(3))
        adc = Mcp3208(transport, reference_volts=3.3)

        for channel in [-1, 8, 1.5, True]:
            with self.subTest(channel=channel), self.assertRaises(ValueError):
                adc.read_raw(channel)
        self.assertEqual(transport.calls, [])

    def test_invalid_reference_voltages(self):
        for reference in [0, -1, float("nan"), float("inf")]:
            with self.subTest(reference=reference), self.assertRaises(ValueError):
                Mcp3208(RecordingTransport(bytes(3)), reference_volts=reference)
