"""High-level USB2ANY device API. Transport is injectable for tests."""
from __future__ import annotations

from typing import Optional, Protocol

from . import protocol as p

VID, PID = 0x2047, 0x0301


class Transport(Protocol):
    def write(self, report: bytes) -> None: ...
    def read(self, timeout_ms: int) -> Optional[bytes]: ...
    def close(self) -> None: ...


class HidTransport:
    """``hidapi``-backed transport (Windows, Linux, macOS)."""

    def __init__(self, serial: Optional[str] = None):
        import hid  # imported lazily so the package imports without hardware libs

        self._dev = hid.device()
        self._dev.open(VID, PID, serial)

    def write(self, report: bytes) -> None:
        if self._dev.write(report) < 0:
            raise OSError("HID write failed")

    def read(self, timeout_ms: int) -> Optional[bytes]:
        data = self._dev.read(p.REPORT_SIZE, timeout_ms)
        return bytes(data) if data else None

    def close(self) -> None:
        self._dev.close()


class USB2ANY:
    def __init__(self, transport: Optional[Transport] = None, serial: Optional[str] = None):
        self._t = transport or HidTransport(serial)
        self._seq = 0

    def _next_seq(self) -> int:
        self._seq = self._seq % 255 + 1  # 1..255, never 0
        return self._seq

    def transfer(self, cmd: int, payload: bytes = b"", timeout_ms: int = 1000) -> bytes:
        seq = self._next_seq()
        self._t.write(p.build_report(cmd, payload, seq))
        raw = self._t.read(timeout_ms)
        if raw is None:
            raise TimeoutError("no reply from USB2ANY")
        rcmd, rseq, data = p.parse_report(raw)
        if rcmd != cmd or rseq != seq:
            raise p.ProtocolError(f"unexpected reply cmd={rcmd:#x} seq={rseq}")
        return data

    def loopback(self, data: bytes) -> bytes:
        return self.transfer(p.CMD_LOOP, data)

    # --- I2C (payload layouts decoded from USB2ANY.dll; NOT yet verified on hardware) ---
    def i2c_control(self, speed: int = 0, ten_bit: bool = False, pullups: bool = False) -> None:
        self.transfer(p.CMD_I2C_CONTROL, bytes([speed, int(ten_bit), int(pullups)]))

    def i2c_register_write(self, address: int, register: int, value: int) -> None:
        self.transfer(p.CMD_I2C_WRITE, bytes([address >> 8, address & 0xFF, 2, register, value]))

    def i2c_register_read_raw(self, address: int, register: int) -> bytes:
        return self.transfer(p.CMD_I2C_READ_WITH_ADDRESS,
                             bytes([address >> 8, address & 0xFF, register, 1]))

    def close(self) -> None:
        self._t.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
