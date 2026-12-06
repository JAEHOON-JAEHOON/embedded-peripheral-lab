"""A byte-oriented SPI transaction contract."""

from dataclasses import dataclass
from typing import Protocol


class SpiTransport(Protocol):
    """A backend bound to one device and its chip-select line."""

    def exchange(self, tx: bytes, *, mode: int, speed_hz: int) -> bytes:
        """Clock MSB first, holding chip select active across the full transfer."""
        ...


class SpiTransferError(OSError):
    """The backend returned an invalid reply."""


@dataclass(frozen=True)
class SpiDevice:
    transport: SpiTransport
    mode: int
    speed_hz: int

    def __post_init__(self) -> None:
        if type(self.mode) is not int or not 0 <= self.mode <= 3:
            raise ValueError("SPI mode must be an integer from 0 to 3")
        if type(self.speed_hz) is not int or self.speed_hz <= 0:
            raise ValueError("SPI speed must be a positive integer in hertz")

    def exchange(self, tx: bytes) -> bytes:
        if not isinstance(tx, bytes):
            raise TypeError("tx must be bytes")
        if not tx:
            raise ValueError("an SPI transaction requires at least one byte")

        rx = self.transport.exchange(tx, mode=self.mode, speed_hz=self.speed_hz)
        if not isinstance(rx, bytes) or len(rx) != len(tx):
            raise SpiTransferError(f"SPI exchange must return exactly {len(tx)} bytes")
        return rx
