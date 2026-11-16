import pytest
from usb2any import USB2ANY, ProtocolError, build_report, crc8, parse_report

# Captured from real hardware: loop-back cmd 0, seq 7, payload 11 22 33
HW_REPLY = bytes.fromhex("3f0b5493030100070000112233") + bytes(51)


def test_crc_matches_hardware_reply():
    assert crc8(bytes.fromhex("0301000700 00112233".replace(" ", ""))) == 0x93


def test_build_matches_hardware_framing():
    assert build_report(0, b"\x11\x22\x33", seq=7) == HW_REPLY


def test_parse_roundtrip():
    assert parse_report(HW_REPLY) == (0, 7, b"\x11\x22\x33")


def test_bad_crc_rejected():
    bad = bytearray(HW_REPLY); bad[3] ^= 0xFF
    with pytest.raises(ProtocolError):
        parse_report(bytes(bad))


class Fake:
    def __init__(self): self.sent = []
    def write(self, r): self.sent.append(r)
    def read(self, t): return build_report(*[parse_report(self.sent[-1])[i] for i in (0,)], parse_report(self.sent[-1])[2], parse_report(self.sent[-1])[1])
    def close(self): pass


def test_loopback_with_fake_transport():
    dev = USB2ANY(transport=Fake())
    assert dev.loopback(b"abc") == b"abc"
