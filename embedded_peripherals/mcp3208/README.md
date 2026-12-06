# MCP3208 ADC driver

Read any of eight single-ended channels using one three-byte SPI mode 0 exchange. `read_raw()` returns a 12-bit code from 0 to 4095. `read_voltage()` takes a fresh sample and scales it using the supplied reference voltage and the ideal 12-bit step size.

```python
from embedded_peripherals.mcp3208 import Mcp3208


def show_voltage(transport, measured_reference_volts):
    adc = Mcp3208(transport, reference_volts=measured_reference_volts)
    print(f"{adc.read_voltage(5):.3f} V")
```

Supply a [transport](../spi/) bound to the converter. Set `reference_volts` to the actual ADC reference voltage and follow the device limits for clock speed, supply voltage, and analog input range.

[Microchip MCP3204/3208 data sheet](https://ww1.microchip.com/downloads/en/DeviceDoc/21298E.pdf)
