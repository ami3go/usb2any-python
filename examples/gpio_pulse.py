"""Generate one firmware-timed GPIO pulse.

IMPORTANT: Set PORT to the intended API port only after checking the USB2ANY
connector pinout and the circuit connected to that signal. A low pulse is
followed by a return to the idle-high state.
"""
from usb2any import USB2ANY

PORT = 0          # Change only after checking the physical pin mapping.
DURATION_US = 100  # Supported range documented by the driver: 5..65535 us.


def main() -> None:
    with USB2ANY() as device:
        # Preset the idle level high, then issue the low pulse.
        states = [0] * 13
        states[PORT] = 2  # 2 = high
        device.gpio_write(states)
        device.gpio_pulse(PORT, DURATION_US, low=True)
    print(f"Generated {DURATION_US} us low pulse on API port {PORT}")


if __name__ == "__main__":
    main()
