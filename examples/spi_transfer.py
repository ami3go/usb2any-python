"""Configure SPI and clock a short test sequence.

Connect a compatible SPI slave and verify its voltage levels, pinout, chip
select behavior and mode before running. A successful command reply does not
prove that MISO data from a real slave is correct (see docs/protocol.md).
"""
from usb2any import USB2ANY

CLOCK_DIVIDER = 24  # 24 MHz / 24 = 1 MHz
TEST_BYTES = bytes((0x9F, 0x00, 0x00, 0x00))


def main() -> None:
    with USB2ANY() as device:
        device.spi_control(
            divider=CLOCK_DIVIDER,
            capture_on_leading_edge=True,
            clock_idle_high=False,
            msb_first=True,
            cs=1,  # chip select per packet
            cs_active_high=False,
        )
        received = device.spi_transfer(TEST_BYTES)

    print(f"TX: {TEST_BYTES.hex(' ')}")
    print(f"RX: {received.hex(' ')}")
    print("Interpret RX only after confirming the attached slave and SPI mode.")


if __name__ == "__main__":
    main()
