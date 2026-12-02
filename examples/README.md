# USB2ANY examples

Run from the repository root after installing the package:

```bash
python -m pip install -e .
python examples/loopback.py
```

| File | API / function | Notes |
| --- | --- | --- |
| `device_info.py` | `firmware_version()`, `controller_type()` | Read device identification |
| `loopback.py` | `loopback()` | Verified HID round-trip |
| `gpio_input.py` | `gpio_control()`, `gpio_read()` | Input-only; does not drive signals |
| `gpio_pulse.py` | `gpio_write()`, `gpio_pulse()` | Drives a selected GPIO; check wiring first |
| `spi_transfer.py` | `spi_control()`, `spi_transfer()` | Real-slave MISO path not yet verified |
| `uart_echo.py` | `uart_control()`, `uart_write()`, `uart_read()` | Requires TX-to-RX loopback; RX path unverified |
| `i2c_register_read.py` | `i2c_control()`, `i2c_register_read_raw()` | Experimental; no real slave verified |

PWM, ADC, DAC, OneWire, μWire and RFFE are not implemented by the current Python API, so there are no runnable examples for those interfaces yet. See the main README's support matrix.

All electrical connections must follow the USB2ANY hardware pinout and the target device's voltage requirements. Never infer physical connector pins from API array indices.
