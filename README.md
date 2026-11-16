# usb2any

Pure-Python, cross-platform driver for the TI USB2ANY adapter over HID (`hidapi`).
No TI DLL needed, so it works the same on Windows and Linux.

**Status: early.** Framing and CRC are verified on hardware (loop-back). I2C command
payloads are decoded but not yet verified; see `docs/protocol.md`.

```python
from usb2any import USB2ANY
with USB2ANY() as dev:
    print(dev.loopback(b"hello"))
```

Linux: install `udev/99-usb2any.rules` into `/etc/udev/rules.d/`, reload, replug.
