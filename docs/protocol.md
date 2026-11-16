# USB2ANY protocol notes

Recovered by static analysis of TI's `USB2ANY.dll` (SDK 2.8) and checked against real
hardware (firmware 2.8.2.0 and 3.1.1.14, `2047:0301`).

## Framing (verified)
- HID report: 64 bytes, id `0x3F`: `3F <n> <packet> <pad>`
- Packet: `54 <crc> <len> 01 00 <seq> 00 <cmd> <payload>`
- CRC-8 poly 0x07, init 0, over bytes after the crc byte; seq increments, skipping 0
- **Reply** packets use the same layout but byte 6 is a signed **status** (0 = OK, negative =
  TI error code, e.g. -26 PARAM_OUT_OF_RANGE, -49 I2C_WRITE_TIMEOUT). Byte 3 is 2 or 3.
- Max payload 0x36 bytes.

## Firmware matters
A unit running TI's generic "MSP430 HID Datapipe" demo firmware answers loop-back only and
echoes every other command back unchanged (status byte stays 0). Real USB2ANY firmware
enumerates with product string "USB2ANY/OneDemo device". Detect it with
`firmware_version()` / `controller_type()` (real firmware: type 1).

## Commands (payload layouts decoded from the DLL)
| cmd | name | payload | verified |
| --- | --- | --- | --- |
| 0x00 | loop-back | any | yes |
| 0x0A | firmware version | - | yes (reply `03 01 01 0E` = 3.1.1.14) |
| 0x6A | controller type | - | yes (1 = USB2ANY) |
| 0x6B | power enable | `[3V3, 5V, adj]` (0 off, 1 on, 2 ignore) | yes |
| 0x18 | power status | `[0,0,5A,5A]` -> bit0 = 3V3 on | yes |
| 0x08 | SPI control | `[phase, idle_high, msb_first, 7bit, cs_type, cs_active_high, div_hi, div_lo]`, rate = 24 MHz / div | accepted; 3.1.1.14 rejects div > ~2400 |
| 0x09 | SPI write+read | `[n, data...]` -> reply `[n, miso...]` | accepted; slave data not yet seen |
| 0x05 | GPIO control | 13 bytes (0 keep, 1 out, 2 in, 3 pull-up, 4 pull-down) | yes |
| 0x06 | GPIO write | 13 bytes (0 keep, 1 low, 2 high) | yes |
| 0x07 | GPIO read | -> 13 state bytes | yes |
| 0x0F | UART control | `[baud_idx, parity, bitdir, charlen, stop, 0]` | accepted |
| 0x12 | UART write | data | accepted |
| 0x01/0x02/0x64 | I2C control/write/read | see device.py | payloads decoded, no slave seen |

SPI pins (10-pin cable): SCLK = GPIO2, MOSI = GPIO4, MISO = GPIO5, CS = GPIO6.

## UART baud limit
Baud index 0-11 only (9600 ... 230400, 300 ... 4800), plus 99 = disable. Indices 12-255
are rejected on both firmware 2.8.2.0 and 3.1.1.14. The BQ79xxx family needs 1 Mbaud, so
TI's own tools may use a path not covered here; unknown.

## Open issues
- UART receive (cmd 0x14) semantics are unclear; every read returned count 0.
- No slave has answered over SPI/UART yet (BQ79600EVM / BQ79616EVM bring-up still pending).
