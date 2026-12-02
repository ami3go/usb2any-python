"""Transmit and poll for UART data using a physical TX-to-RX loopback.

Connect the adapter UART TX and RX signals together as specified by the
USB2ANY pinout, with compatible logic levels. UART baud indices are
firmware-dependent: index 4 is 115200 baud on firmware 2.8.2.0. Confirm the
mapping for your installed firmware before running.
"""
import time

from usb2any import USB2ANY

BAUD_INDEX = 4
MESSAGE = b"USB2ANY UART loopback\r\n"


def main() -> None:
    with USB2ANY() as device:
        device.uart_control(BAUD_INDEX)
        device.uart_write(MESSAGE)
        time.sleep(0.1)
        received = device.uart_read()

    print(f"TX: {MESSAGE!r}")
    print(f"RX: {received!r}")
    print("An empty RX result may indicate no data was received; the RX path is not yet hardware-verified.")


if __name__ == "__main__":
    main()
