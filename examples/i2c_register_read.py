"""Experimental I2C register-read example.

The I2C payload layout in this driver was decoded from TI's DLL but has not
been verified against a real I2C slave. Change the address/register for your
target. The example intentionally prints raw reply bytes rather than claiming
a decoded register value.
"""
from usb2any import USB2ANY

I2C_ADDRESS = 0x50  # Illustrative 7-bit address; replace with your target.
REGISTER = 0x00


def main() -> None:
    with USB2ANY() as device:
        device.i2c_control()
        raw = device.i2c_register_read_raw(I2C_ADDRESS, REGISTER)

    print(f"Raw I2C reply: {raw.hex(' ')}")
    print("This command layout is experimental and requires hardware validation.")


if __name__ == "__main__":
    main()
