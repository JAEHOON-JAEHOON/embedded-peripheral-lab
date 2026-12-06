import unittest

from embedded_peripherals.spi import SpiDevice, SpiTransferError
from tests.support import RecordingTransport


class SpiTests(unittest.TestCase):
    def test_per_device_configuration_and_reply(self):
        transport = RecordingTransport(b"\xC0\x9A")
        first = SpiDevice(transport, mode=0, speed_hz=250_000)
        second = SpiDevice(transport, mode=3, speed_hz=1_000_000)

        self.assertEqual(first.exchange(b"\x00\xFF"), b"\xC0\x9A")
        self.assertEqual(second.exchange(b"\x02\x03"), b"\xC0\x9A")
        self.assertEqual(transport.calls, [
            (b"\x00\xFF", 0, 250_000),
            (b"\x02\x03", 3, 1_000_000),
        ])

    def test_invalid_configuration(self):
        for mode, speed in [(-1, 1), (4, 1), (True, 1), (0, 0), (0, -1)]:
            with self.subTest(mode=mode, speed=speed), self.assertRaises(ValueError):
                SpiDevice(RecordingTransport(b""), mode=mode, speed_hz=speed)

    def test_invalid_payload_never_reaches_backend(self):
        transport = RecordingTransport(b"\x00")
        device = SpiDevice(transport, mode=0, speed_hz=250_000)

        with self.assertRaises(TypeError):
            device.exchange([0])
        with self.assertRaises(ValueError):
            device.exchange(b"")
        self.assertEqual(transport.calls, [])

    def test_short_long_and_non_bytes_reply(self):
        for reply in [b"", b"\x00\x01", bytearray([0])]:
            with self.subTest(reply=reply), self.assertRaises(SpiTransferError):
                SpiDevice(RecordingTransport(reply), 0, 250_000).exchange(b"\x00")
