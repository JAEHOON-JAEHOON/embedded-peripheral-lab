"""SPI read driver for the MAX31855 thermocouple converter."""

from dataclasses import dataclass
from enum import IntFlag

from embedded_peripherals.spi import SpiDevice, SpiTransport


class ThermocoupleFault(IntFlag):
    NONE = 0
    OPEN_CIRCUIT = 1
    SHORT_TO_GROUND = 2
    SHORT_TO_SUPPLY = 4


@dataclass(frozen=True)
class TemperatureReading:
    thermocouple_c: float | None
    cold_junction_c: float
    faults: ThermocoupleFault


def _signed(value: int, width: int) -> int:
    sign_bit = 1 << (width - 1)
    return (value ^ sign_bit) - sign_bit


def decode_frame(reply: bytes) -> TemperatureReading:
    """Decode one 32-bit frame from the device."""
    if len(reply) != 4:
        raise ValueError("MAX31855 frame must contain four bytes")

    word = int.from_bytes(reply, "big")
    faults = ThermocoupleFault(word & 0b111)
    fault_summary = bool(word & (1 << 16))
    if word & ((1 << 17) | (1 << 3)) or fault_summary != bool(faults):
        raise ValueError("MAX31855 frame has inconsistent status bits")

    cold_junction = _signed((word >> 4) & 0xFFF, 12) * 0.0625
    thermocouple = None if faults else _signed(word >> 18, 14) * 0.25
    return TemperatureReading(thermocouple, cold_junction, faults)


class Max31855:
    def __init__(self, transport: SpiTransport, *, speed_hz: int = 1_000_000):
        self._device = SpiDevice(transport, mode=0, speed_hz=speed_hz)
        if speed_hz > 5_000_000:
            raise ValueError("MAX31855 SPI speed must not exceed 5 MHz")

    def read(self) -> TemperatureReading:
        return decode_frame(self._device.exchange(bytes(4)))
