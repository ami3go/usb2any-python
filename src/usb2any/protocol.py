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
CMD_I2C_READ_WITH_ADDRESS = 0x64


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
