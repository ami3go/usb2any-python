# USB2ANY for Python

A pure-Python HID driver for the **Texas Instruments USB2ANY** interface adapter. It communicates through `hidapi` and does not require TI's Windows DLL.

> [!WARNING]
> This project is early-stage. The USB HID framing and CRC are verified against hardware. Individual peripheral commands have different verification levels; do not assume that an accepted command means the attached bus or peripheral is working. See the [interface support matrix](#interface-support-and-verification) and [protocol notes](docs/protocol.md).

## Features

- Cross-platform HID transport built on `hidapi` (Windows, Linux and macOS; verify the target OS and device permissions in your environment).
- Context-manager API and injectable transport for hardware-free tests.
- USB2ANY HID packet framing, CRC-8 validation, sequence checking and TI status-code errors.
- Device information and external power control.
- Current peripheral API: I²C, SPI, UART and GPIO, including firmware-timed GPIO pulses.

## Installation

Python 3.9 or newer is required.

```bash
python -m pip install usb2any
```

For development from a clone:

```bash
git clone https://github.com/ami3go/usb2any-python.git
cd usb2any-python
python -m pip install -e ".[dev]"
pytest
```

The package is named `usb2any`. If it has not been published to the package index, install it from the clone using the development command above.

### Linux device permissions

Install the supplied udev rule, then reload the rules and reconnect the adapter:

```bash
sudo install -m 0644 udev/99-usb2any.rules /etc/udev/rules.d/99-usb2any.rules
sudo udevadm control --reload-rules
sudo udevadm trigger
```

The rule grants access to USB2ANY devices with VID:PID `2047:0301`. Review the permissions policy for your system before installing it.

## Quick start

Connect a USB2ANY adapter and run a loop-back check:

```python
from usb2any import USB2ANY

with USB2ANY() as device:
    response = device.loopback(b"hello USB2ANY")
    print(response)
```

The loop-back command checks the host-to-device HID transport and reply framing. It does **not** prove that I²C, SPI, UART or GPIO wiring is correct.

## Interface support and verification

The table describes what this Python repository currently exposes. Verification is deliberately separated from API presence.

| Interface / function | Python API | Current evidence / limitation |
| --- | --- | --- |
| HID transport and loop-back | `USB2ANY.loopback()` | Framing, CRC and loop-back verified against hardware |
| I²C | `i2c_control()`, `i2c_register_write()`, `i2c_register_read_raw()` | Payload layouts decoded from TI's DLL; **not verified with a real I²C slave** |
| SPI | `spi_control()`, `spi_transfer()` | Control and transfer commands accepted; **real-slave MISO data not yet verified** |
| UART | `uart_control()`, `uart_write()`, `uart_read()`, `uart_set_mode()` | Control/write accepted; receive path not yet verified end-to-end |
| GPIO | `gpio_control()`, `gpio_write()`, `gpio_read()`, `gpio_pulse()` | GPIO output high/low readback and timed pulse verified |
| PWM | `usb2any.pwm` configuration/planning only | TI-native PWM is documented; no HID command or device-control API until raw payload encoding is proven. See [PWM investigation](docs/pwm-investigation.md) |
| ADC | — | Not implemented in this Python driver |
| DAC | — | Not implemented in this Python driver |
| OneWire | — | Not implemented in this Python driver |
| μWire | — | Not implemented in this Python driver |
| RFFE | — | Not implemented in this Python driver |

A protocol/interface being available on USB2ANY hardware does not mean that this repository already implements it. The entries marked “not implemented” are intentionally not represented by placeholder scripts that would imply working support.

## Examples

Runnable scripts are in [`examples/`](examples/). From the repository root, install the package in editable mode and run the relevant script:

```bash
python -m pip install -e .
python examples/device_info.py
python examples/loopback.py
```

| Example | What it demonstrates | Verification note |
| --- | --- | --- |
| [device_info.py](examples/device_info.py) | Firmware version and controller type | Device queries verified on firmware 2.8.2.0 and 3.1.1.14 |
| [loopback.py](examples/loopback.py) | HID transport and protocol round-trip | Hardware verified |
| [gpio_input.py](examples/gpio_input.py) | Configure GPIO inputs and read state bytes | GPIO readback verified; consult the adapter pinout for physical port mapping |
| [gpio_pulse.py](examples/gpio_pulse.py) | Generate a timed GPIO pulse | Pulse command verified; select the correct physical port before running |
| [spi_transfer.py](examples/spi_transfer.py) | Configure SPI and clock a byte sequence | Command accepted; real-slave MISO result remains unverified |
| [uart_echo.py](examples/uart_echo.py) | UART transmit and non-blocking receive | Receive path not yet verified; requires a correctly wired UART loopback |
| [i2c_register_read.py](examples/i2c_register_read.py) | Configure I²C and issue a register read | Experimental: payload layout decoded, not hardware-verified |

### Hardware and electrical precautions

- Check the USB2ANY connector pinout and voltage levels before wiring any target. Do not infer physical pin numbers from GPIO array indices.
- Make sure the target and adapter share a suitable ground and that signal voltages are compatible.
- Use only one driver/application to control the adapter at a time.
- SPI, UART and I²C examples require correctly connected external hardware. An empty bus or wrong address may return a protocol error or no useful data.
- The I²C example uses an illustrative 7-bit address and register. Change them to match your target.
- The GPIO pulse example drives a selected port. Verify the port and connected circuit before execution.
- External power outputs are not enabled automatically by these examples.

## Basic API

```python
from usb2any import USB2ANY, USB2ANYError

try:
    with USB2ANY() as device:
        print("Firmware:", device.firmware_version())
        print("Controller type:", device.controller_type())
        print("GPIO states:", device.gpio_read().hex())
except TimeoutError as exc:
    print("USB2ANY did not reply:", exc)
except USB2ANYError as exc:
    print("USB2ANY command failed:", exc)
```

The constructor also accepts an injectable transport for tests:

```python
device = USB2ANY(transport=my_transport)
```

See the source and [protocol notes](docs/protocol.md) for command details and known limitations.

## Error handling

- `TimeoutError`: no HID reply arrived before the command timeout.
- `USB2ANYError`: the adapter returned a negative TI status code. The exception exposes `cmd` and `status`.
- `ProtocolError`: malformed report, invalid CRC, unexpected framing or sequence mismatch.
- `OSError`: HID transport-level failure.

## Project status

This is an actively developing reverse-engineered driver, not a complete replacement for TI's USB2ANY Explorer software. Verified behavior is documented separately from decoded or partially tested command layouts. Contributions that add a peripheral should include protocol evidence, hardware-free tests, and a hardware verification record where applicable.

## References

- [TI USB2ANY product page](https://www.ti.com/tool/USB2ANY)
- [Protocol notes in this repository](docs/protocol.md)
- [TI USB2ANY Explorer](https://www.ti.com/tool/USB2ANY)

## License

See the repository license file.