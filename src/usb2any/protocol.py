"""USB2ANY HID packet framing (recovered from TI's USB2ANY.dll, verified by loop-back).

HID report (64 bytes, report id 0x3F)::

    3F <n> <packet: n bytes> <zero padding to 64>

Packet::

    54 <crc> <len> 01 00 <seq> 00 <cmd> <payload: len bytes>

``crc`` is CRC-8 (poly 0x07, init 0) over every packet byte after ``crc``.
"""
from __future__ import annotations

REPORT_ID = 0x3F
REPORT_SIZE = 64
START = 0x54
MAX_PAYLOAD = 0x36  # the DLL rejects larger payloads

# Command ids (from TI USB2ANY_API_Defs.h)
CMD_LOOP = 0x00
CMD_I2C_CONTROL = 0x01
CMD_I2C_WRITE = 0x02
CMD_GPIO_WRITE_CONTROL = 0x05
CMD_GPIO_WRITE_STATES = 0x06
CMD_GPIO_READ_STATES = 0x07
CMD_SPI_CONTROL = 0x08
CMD_SPI_WRITE_AND_READ = 0x09
CMD_FIRMWARE_VERSION = 0x0A
CMD_UART_CONTROL = 0x0F
CMD_UART_WRITE = 0x12
CMD_UART_SET_MODE = 0x13
CMD_UART_READ = 0x14
CMD_POWER_READ_STATUS = 0x18
CMD_GPIO_WRITE_PULSE = 0x58
CMD_I2C_READ_WITH_ADDRESS = 0x64
CMD_GET_CONTROLLER_TYPE = 0x6A
CMD_POWER_ENABLE = 0x6B

# Status codes returned in byte 6 of a reply (signed). From TI USB2ANY_API_Defs.h.
ERROR_NAMES = {
    -9: "COM_READ_TIMEOUT", -12: "DEVICE_NOT_FOUND", -21: "ADDRESS_OUT_OF_RANGE",
    -22: "INVALID_FUNCTION_CODE", -23: "BAD_PACKET_SIZE", -25: "OPERATION_FAILED",
    -26: "PARAM_OUT_OF_RANGE", -27: "PACKET_OUT_OF_SEQUENCE", -28: "INVALID_PACKET_HEADER",
    -29: "UNIMPLEMENTED_FUNCTION", -44: "I2C_ADDR_NAK", -45: "I2C_DATA_NAK",
    -49: "I2C_WRITE_TIMEOUT",
}


class ProtocolError(Exception):
    pass


def crc8(data: bytes) -> int:
    crc = 0
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = ((crc << 1) & 0xFF) ^ (0x07 if crc & 0x80 else 0)
    return crc


def build_report(cmd: int, payload: bytes = b"", seq: int = 1) -> bytes:
    if len(payload) > MAX_PAYLOAD:
        raise ProtocolError(f"payload too long ({len(payload)} > {MAX_PAYLOAD})")
    body = bytes([len(payload), 1, 0, seq & 0xFF, 0, cmd]) + payload
    packet = bytes([START, crc8(body)]) + body
    report = bytes([REPORT_ID, len(packet)]) + packet
    return report + bytes(REPORT_SIZE - len(report))


def parse_report(report: bytes) -> tuple[int, int, bytes]:
    """Return ``(cmd, seq, payload)``; raises :class:`ProtocolError` if invalid."""
    if len(report) < 10 or report[0] != REPORT_ID:
        raise ProtocolError("not a USB2ANY report")
    n = report[1]
    pkt = report[2:2 + n]
    if len(pkt) < 8 or pkt[0] != START:
        raise ProtocolError("bad start byte")
    if crc8(pkt[2:]) != pkt[1]:
        raise ProtocolError("bad CRC")
    length = pkt[2]
    if len(pkt) != 8 + length:
        raise ProtocolError("length mismatch")
    return pkt[7], pkt[5], bytes(pkt[8:])


def parse_reply(report: bytes) -> tuple[int, int, int, bytes]:
    """Return ``(cmd, seq, status, payload)``. ``status`` is the signed byte at packet
    offset 6: 0 = OK, negative = TI error code. (Firmware that merely echoes requests,
    such as TI's generic HID demo, returns the request's own 0x00 there.)"""
    cmd, seq, payload = parse_report(report)
    status = report[2 + 6]
    return cmd, seq, status - 256 if status > 127 else status, payload
