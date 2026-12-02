"""Configure the 13 GPIO entries as inputs and print their returned state bytes.

Use the USB2ANY hardware pinout to identify the physical signal corresponding
to each API entry. This script deliberately does not drive any output.
"""
from usb2any import USB2ANY


def main() -> None:
    functions = [2] * 13  # 2 = input
    with USB2ANY() as device:
        device.gpio_control(functions)
        states = device.gpio_read()

    print(f"GPIO state bytes ({len(states)}): {states.hex(' ')}")
    print("Raw values are reported in API order; consult the hardware pinout.")


if __name__ == "__main__":
    main()
