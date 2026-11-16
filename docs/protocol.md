# USB2ANY protocol notes

Recovered by static analysis of TI's `USB2ANY.dll` (SDK 2.8) and checked against a real device.

- HID report: 64 bytes, id `0x3F`: `3F <n> <packet> <pad>`
- Packet: `54 <crc> <len> 01 00 <seq> 00 <cmd> <payload>`
- CRC-8 poly 0x07, init 0, over bytes after the crc byte
- seq increments, skipping 0
- Max payload 0x36 bytes

## Verified
- Loop-back (cmd 0) round-trips with valid CRC on hardware.

## Decoded from the DLL, NOT yet verified on hardware
- I2C control (cmd 1): `[speed, addr_len, pullups]`
- I2C register write (cmd 2): `[addr_hi, addr_lo, 2, reg, value]`
- I2C register read (cmd 0x64): `[addr_hi, addr_lo, reg, 1]`

## Open issue
On the test unit every command other than loop-back is echoed back with no data
(controller type 0x6A, board revision 0x71, I2C read). The reply path/handshake
used by the DLL (asynchronous receive thread) is not yet understood. A USBPcap
capture of TI's tool doing an I2C read would settle it.
