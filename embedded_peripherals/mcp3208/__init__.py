"""Single-ended SPI read driver for the MCP3208 ADC."""

from math import isfinite

from embedded_peripherals.spi import SpiDevice, SpiTransport


class Mcp3208:
    def __init__(
        self,
        transport: SpiTransport,
        *,
        reference_volts: float,
        speed_hz: int = 250_000,
    ):
        if not isfinite(reference_volts) or reference_volts <= 0:
            raise ValueError("reference voltage must be positive and finite")
        self._device = SpiDevice(transport, mode=0, speed_hz=speed_hz)
        self._reference_volts = reference_volts

    def read_raw(self, channel: int) -> int:
        if type(channel) is not int or not 0 <= channel <= 7:
            raise ValueError("ADC channel must be an integer from 0 to 7")

        # Start and single-ended bits follow five padding clocks.
        command = bytes((0b110 | (channel >> 2), (channel & 0b11) << 6, 0))
        reply = self._device.exchange(command)
        return ((reply[1] & 0x0F) << 8) | reply[2]

    def read_voltage(self, channel: int) -> float:
        return self.read_raw(channel) * self._reference_volts / 4096
