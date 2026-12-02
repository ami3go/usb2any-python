"""Print USB2ANY firmware and controller identification."""
from usb2any import USB2ANY


def main() -> None:
    with USB2ANY() as device:
        print(f"Firmware version: {device.firmware_version()}")
        controller = device.controller_type()
        print(f"Controller type: {controller} (1 means USB2ANY)")


if __name__ == "__main__":
    main()
