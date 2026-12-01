import pytest
from usb2any import USB2ANY, ProtocolError, build_report, crc8, parse_reply, parse_report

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


# Replies captured from firmware 3.1.1.14 / 2.8.2.0 hardware
def _rep(hexstr):
    b = bytes.fromhex(hexstr)
    return bytes([0x3F, len(b)]) + b + bytes(62 - len(b))


def test_parse_reply_ok_and_error_status():
    assert parse_reply(_rep("54a8030200150001000000"))[2:] == (0, b"\x00\x00\x00")
    # I2C read with no slave: status byte 0xCF = -49 (I2C_WRITE_TIMEOUT)
    cmd, seq, status, pl = parse_reply(_rep("546c00030016cf64"))
    assert (cmd, status, pl) == (0x64, -49, b"")


def test_error_status_raises():
    from usb2any import USB2ANYError

    class T:
        def write(self, r): self.r = r
        def read(self, t): return _rep("546c00030016cf64")
        def close(self): pass
    d = USB2ANY(transport=T()); d._seq = 0x15
    with pytest.raises(USB2ANYError, match="I2C_WRITE_TIMEOUT"):
        d.transfer(0x64, b"\x00\x50\x00\x01")


def test_uart_read_and_gpio_pulse_payloads():
    sent = []

    class T:
        def write(self, r): sent.append(r)
        def read(self, t):
            cmd, pl, seq = parse_report(sent[-1])[0], parse_report(sent[-1])[2], parse_report(sent[-1])[1]
            body = bytes([0, 1, 0, seq, 0, cmd])
            if cmd == 0x14:
                body = bytes([4]) + body[1:] + bytes([3, 0xAA, 0xBB, 0xCC])
            else:
                body = bytes([len(pl)]) + body[1:] + pl
            from usb2any.protocol import crc8
            pkt = bytes([0x54, crc8(body)]) + body
            return bytes([0x3F, len(pkt)]) + pkt + bytes(62 - len(pkt))
        def close(self): pass
    d = USB2ANY(transport=T())
    assert d.uart_read(100) == b"\xaa\xbb\xcc"
    assert parse_report(sent[-1])[2] == bytes([53])          # clamped to the 53-byte limit
    d.gpio_pulse(4, 2750)
    assert parse_report(sent[-1])[0] == 0x58 and parse_report(sent[-1])[2] == bytes([4, 0, 0x0A, 0xBE])
