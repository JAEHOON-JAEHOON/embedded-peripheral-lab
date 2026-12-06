# Embedded Peripheral Lab

Portable Python examples for SPI communication, thermocouple measurement, and analog data acquisition. Each driver uses a small transport contract so the same protocol code can run with scripted responses or a hardware adapter.

| Module | What it demonstrates |
| --- | --- |
| [SPI device](embedded_peripherals/spi/) | Transaction boundaries, per-device mode and speed, and reply validation |
| [MAX31855 thermocouple](embedded_peripherals/max31855/) | Signed fixed-point decoding and open or short-circuit fault handling |
| [MCP3208 ADC](embedded_peripherals/mcp3208/) | Channel selection, 12-bit sample extraction, and reference-voltage scaling |

## Run locally

From the repository root with Python 3.10 or later:

```sh
python -m examples.demo
python -m unittest discover -v
```

The demo uses fixed sample frames and prints:

```text
Thermocouple 42.25 °C, cold junction 23.00 °C
ADC channel 5: 2048 counts, 1.650 V
```

## Connect a backend

Implement [`SpiTransport.exchange`](embedded_peripherals/spi/) for a single selected device. Wire chip select and choose the bus in the adapter, then inject the adapter into a driver. The driver handles the bytes and the adapter handles timing and electrical configuration.

The tests exercise transfer lengths, device command bytes, signed values, faults, ADC endpoints, and invalid input. The demo and tests validate software behavior with simulated responses. Electrical timing and accuracy require testing with real hardware.
