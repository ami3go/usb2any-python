"""Verify the USB2ANY HID command/reply path with the loop-back command."""
from usb2any import USB2ANY


def main() -> None:
    payload = b"hello USB2ANY"
    with USB2ANY() as device:
        response = device.loopback(payload)

    print(f"Sent:     {payload!r}")
    print(f"Received: {response!r}")
    if response != payload:
        raise RuntimeError("USB2ANY loop-back payload did not match")


if __name__ == "__main__":
    main()
