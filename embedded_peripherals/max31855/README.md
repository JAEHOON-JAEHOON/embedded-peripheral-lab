# MAX31855 thermocouple driver

Read the thermocouple and cold-junction temperatures from the most recent conversion. The driver performs one four-byte SPI mode 0 transaction and decodes signed readings in degrees Celsius. Open circuit and shorts to ground or supply are represented by a fault bitmask. A fault leaves `thermocouple_c` as `None`.

```python
from embedded_peripherals.max31855 import Max31855


def show_temperature(transport):
    reading = Max31855(transport).read()
    if reading.faults:
        print(f"Fault flags: {int(reading.faults):03b}")
    else:
        print(f"{reading.thermocouple_c:.2f} °C")
```

Supply a [transport](../spi/) bound to the converter. The backend transmits four dummy bytes to produce the clock. The converter only needs the clock, chip select, and receive data signals on the host side of SPI. Follow the data sheet for electrical connections and give the converter time to finish its first conversion after power-up. `read()` retrieves the available frame immediately.

[Analog Devices MAX31855 data sheet](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX31855.pdf)
