# SPI device

`SpiDevice` validates mode and speed, then delegates a full-duplex byte exchange to a backend. The caller receives one response byte for each transmitted byte.

```python
from embedded_peripherals.spi import SpiDevice


class Loopback:
    def exchange(self, tx: bytes, *, mode: int, speed_hz: int) -> bytes:
        return tx


device = SpiDevice(Loopback(), mode=0, speed_hz=250_000)
assert device.exchange(bytes.fromhex("A5 00")) == bytes.fromhex("A5 00")
```

A hardware adapter binds a controller and a chip-select line. Apply the requested mode and frequency, transfer 8-bit words MSB first, and keep chip select asserted for all bytes in one exchange. Shared-bus adapters should hold their bus lock across configuration and transfer. Driver-specific limits still apply to the requested clock.
