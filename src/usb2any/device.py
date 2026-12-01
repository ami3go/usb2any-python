"""High-level USB2ANY device API. Transport is injectable for tests."""
from __future__ import annotations

from typing import Optional, Protocol

from . import protocol as p

VID, PID = 0x2047, 0x0301

# UART_Control baud index that gives 1 Mbaud on firmware 3.1.1.14 ("BQAutoEval"); verified
# against a BQ79600EVM + BQ79616EVM chain. The same index is 2400 baud on firmware 2.8.2.0.
UART_1MBAUD_INDEX = 10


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


class USB2ANYError(Exception):
    def __init__(self, cmd: int, status: int):
        self.cmd, self.status = cmd, status
        super().__init__(f"command {cmd:#04x} failed: {p.ERROR_NAMES.get(status, 'error')} ({status})")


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
        rcmd, rseq, status, data = p.parse_reply(raw)
        if rcmd != cmd or rseq != seq:
            raise p.ProtocolError(f"unexpected reply cmd={rcmd:#x} seq={rseq}")
        if status < 0:
            raise USB2ANYError(cmd, status)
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

    # --- device info / power (verified on firmware 2.8.2.0 and 3.1.1.14) ---
    def firmware_version(self) -> str:
        return ".".join(str(b) for b in self.transfer(p.CMD_FIRMWARE_VERSION))

    def controller_type(self) -> int:
        return self.transfer(p.CMD_GET_CONTROLLER_TYPE)[0]

    def power_enable(self, v3v3: bool, v5v0=None, adj=None) -> None:
        """Switch the +3.3 V external output (None = leave 5 V / adjustable unchanged)."""
        tri = lambda v: 2 if v is None else int(bool(v))  # noqa: E731
        self.transfer(p.CMD_POWER_ENABLE, bytes([int(bool(v3v3)), tri(v5v0), tri(adj)]))

    def power_status(self) -> int:
        return self.transfer(p.CMD_POWER_READ_STATUS, bytes([0, 0, 0x5A, 0x5A]))[0]

    # --- SPI (verified: status OK; MISO data not yet seen from a real slave) ---
    def spi_control(self, divider: int, *, capture_on_leading_edge: bool = True,
                    clock_idle_high: bool = False, msb_first: bool = True,
                    seven_bit: bool = False, cs: int = 1, cs_active_high: bool = False) -> None:
        """bit rate = 24 MHz / divider. cs: 0 per byte, 1 per packet, 2 per word, 3 none.
        Firmware 3.1.1.14 rejects dividers above ~2400 (slowest clock 10 kHz)."""
        self.transfer(p.CMD_SPI_CONTROL, bytes([int(capture_on_leading_edge), int(clock_idle_high),
                                                int(msb_first), int(seven_bit), cs,
                                                int(cs_active_high), divider >> 8, divider & 0xFF]))

    def spi_transfer(self, data: bytes) -> bytes:
        """Write ``data`` (<= 54 bytes) and return the bytes clocked in on MISO."""
        rep = self.transfer(p.CMD_SPI_WRITE_AND_READ, bytes([len(data)]) + bytes(data))
        return rep[1:1 + len(data)]

    # --- GPIO (verified by output-high/low readback) ---
    def gpio_control(self, functions) -> None:
        """functions: 13 entries, 0 no change, 1 output, 2 input, 3 pull-up, 4 pull-down."""
        self.transfer(p.CMD_GPIO_WRITE_CONTROL, bytes(functions))

    def gpio_write(self, states) -> None:
        """states: 13 entries, 0 no change, 1 low, 2 high."""
        self.transfer(p.CMD_GPIO_WRITE_STATES, bytes(states))

    def gpio_read(self) -> bytes:
        return self.transfer(p.CMD_GPIO_READ_STATES)

    # --- UART (control/write accepted; receive path unverified) ---
    def uart_control(self, baud_index: int, parity: int = 0) -> None:
        """baud_index 0..11 (firmware 2.8.2.0: 9600, 19200, 38400, 57600, 115200, 230400,
        300, 320, 600, 1200, 2400, 4800); 99 disables. 12+ is rejected on both firmwares.
        On 3.1.1.14 index 10 is 1 Mbaud (see ``UART_1MBAUD_INDEX``)."""
        self.transfer(p.CMD_UART_CONTROL, bytes([baud_index, parity, 0, 0, 0, 0]))

    def uart_write(self, data: bytes) -> None:
        self.transfer(p.CMD_UART_WRITE, bytes(data))

    def uart_read(self, max_bytes: int = 53) -> bytes:
        """Return the bytes received so far (up to ``max_bytes`` <= 53); never blocks.
        Reply payload is ``[count, data...]``."""
        rep = self.transfer(p.CMD_UART_READ, bytes([min(max_bytes, 53)]))
        return rep[1:1 + rep[0]] if rep and rep[0] else b""

    def uart_set_mode(self, mode: int = 0) -> None:
        """0 normal, 1 receiver off, 2 receive-after-transmit."""
        self.transfer(p.CMD_UART_SET_MODE, bytes([mode >> 8, mode & 0xFF]))

    # --- timed GPIO pulse (generated by the firmware, so width is accurate to ~0.5 %) ---
    def gpio_pulse(self, port: int, duration_us: int, *, low: bool = True) -> None:
        """Pulse ``port`` low (or high) for ``duration_us`` (5..65535). The pin ends in its
        idle state (high for a low pulse). Call with 0 first to preset the idle level."""
        self.transfer(p.CMD_GPIO_WRITE_PULSE,
                      bytes([port, 0 if low else 1, duration_us >> 8, duration_us & 0xFF]))

    def close(self) -> None:
        self._t.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
