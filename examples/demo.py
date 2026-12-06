"""Show the drivers with synthetic readings and no attached hardware."""

from embedded_peripherals.max31855 import Max31855
from embedded_peripherals.mcp3208 import Mcp3208


class FixedReply:
    def __init__(self, reply: bytes):
        self._reply = reply

    def exchange(self, tx: bytes, *, mode: int, speed_hz: int) -> bytes:
        return self._reply


def main() -> None:
    converter = Max31855(FixedReply(bytes.fromhex("02 A4 17 00")))
    reading = converter.read()
    print(f"Thermocouple {reading.thermocouple_c:.2f} °C, "
          f"cold junction {reading.cold_junction_c:.2f} °C")

    adc = Mcp3208(FixedReply(bytes.fromhex("00 08 00")), reference_volts=3.3)
    raw_code = adc.read_raw(5)
    voltage = adc.read_voltage(5)
    print(f"ADC channel 5: {raw_code} counts, {voltage:.3f} V")


if __name__ == "__main__":
    main()
