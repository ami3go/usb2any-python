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
| 0x12 | UART write | data (<= 54 bytes) | yes |
| 0x14 | UART read | `[max]` -> reply `[count, data...]`, non-blocking | yes |
| 0x58 | GPIO pulse | `[port, 0=low pulse/1=high, dur_hi, dur_lo]` (us) | yes (used as BQ79600 wake ping) |
| 0x01/0x02/0x64 | I2C control/write/read | see device.py | payloads decoded, no slave seen |

SPI pins (10-pin cable): SCLK = GPIO2, MOSI = GPIO4, MISO = GPIO5, CS = GPIO6.

## UART baud
Baud index 0-11 only, plus 99 = disable; 12-255 are rejected on both firmwares. On
**firmware 3.1.1.14 (BQAutoEval) index 10 is 1 Mbaud** (verified: a BQ79600EVM + 2x
BQ79616EVM chain answered a broadcast read at index 10 and at no other index). On
firmware 2.8.2.0 the highest rate is 230400, which cannot talk to BQ79xxx parts.

## Open issues
- SPI MISO data from a real slave has not been seen yet (UART path is the working one).


## PWM (SDK capability documented; HID encoding not yet decoded)

TI SDK 2.8.2 documents `u2aPWM_Control` and four PWM channels. The SDK header in the TI sample package identifies `Cmd_PWM_Write_Control = 0x16`. The API describes timer modes, clock dividers, compare registers, and output modes, but the available documentation does not establish the raw HID payload field order, field widths, or endianness.

The hardware guide identifies these signal aliases: PWM0/GPIO7, PWM1/GPIO6 (shared with SPI chip-select), PWM2/GPIO3, and dedicated PWM3. Connector pin numbers must be verified against the correct cable drawing.

See [PWM protocol investigation](pwm-investigation.md) for source references, known/unknown evidence, and the implementation gate. The offline configuration/planning helpers do not communicate with the adapter. **Do not send command 0x16 or expose a PWM device-control API until the raw packet encoding has been recovered and validated.**
