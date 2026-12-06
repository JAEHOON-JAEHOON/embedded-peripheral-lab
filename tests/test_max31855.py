import unittest

from embedded_peripherals.max31855 import Max31855, ThermocoupleFault, decode_frame
from tests.support import RecordingTransport


class Max31855Tests(unittest.TestCase):
    def test_positive_frame_and_wire_operation(self):
        transport = RecordingTransport(bytes.fromhex("02 A4 17 00"))
        reading = Max31855(transport).read()

        self.assertEqual(reading.thermocouple_c, 42.25)
        self.assertEqual(reading.cold_junction_c, 23.0)
        self.assertEqual(reading.faults, ThermocoupleFault.NONE)
        self.assertEqual(transport.calls, [(bytes(4), 0, 1_000_000)])

    def test_negative_values(self):
        reading = decode_frame(bytes.fromhex("FF FC FF F0"))
        self.assertEqual(reading.thermocouple_c, -0.25)
        self.assertEqual(reading.cold_junction_c, -0.0625)

    def test_each_fault_suppresses_thermocouple_reading(self):
        for fault in ThermocoupleFault:
            with self.subTest(fault=fault):
                reading = decode_frame(bytes((0x02, 0xA5, 0x17, int(fault))))
                self.assertIsNone(reading.thermocouple_c)
                self.assertEqual(reading.cold_junction_c, 23.0)
                self.assertEqual(reading.faults, fault)

    def test_malformed_frames(self):
        for value in ["02 A4 17", "02 A5 17 00", "02 A4 17 01", "02 A6 17 00", "02 A4 17 08"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                decode_frame(bytes.fromhex(value))

    def test_clock_limit(self):
        with self.assertRaises(ValueError):
            Max31855(RecordingTransport(bytes(4)), speed_hz=5_000_001)
