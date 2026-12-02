"""Transport-independent PWM configuration helpers.

This module deliberately does not send USB2ANY commands. TI documents the PWM
register model, but the raw HID payload layout is not yet known.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
import math


PWM_CLOCK_HZ = 24_000_000
COMPARE_REGISTER_MAX = 0xFFFF


class PWMChannel(IntEnum):
    PWM0 = 0
    PWM1 = 1
    PWM2 = 2
    PWM3 = 3


class PWMTimerMode(IntEnum):
    STOP = 0
    UP = 1
    CONTINUOUS = 2
    UP_DOWN = 3


class PWMClockDivider(IntEnum):
    DIV_1 = 1
    DIV_2 = 2
    DIV_4 = 4
    DIV_8 = 8


class PWMOutputMode(IntEnum):
    """TI output-mode selector; numeric values are documented, not aliases."""
    MODE_0 = 0
    MODE_1 = 1
    MODE_2 = 2
    MODE_3 = 3
    MODE_4 = 4
    MODE_5 = 5
    MODE_6 = 6
    MODE_7 = 7


@dataclass(frozen=True)
class PWMConfig:
    """Validated register-level configuration; not a device command.

    compare0 is the period/frequency register and compare1 is the output
    compare point. Their electrical waveform semantics depend on timer and
    output modes and have not yet been hardware-characterized by this project.
    """
    channel: PWMChannel
    timer_mode: PWMTimerMode
    clock_divider: PWMClockDivider
    output_mode: PWMOutputMode
    compare0: int
    compare1: int

    def __post_init__(self) -> None:
        enum_fields = (
            ("channel", PWMChannel),
            ("timer_mode", PWMTimerMode),
            ("clock_divider", PWMClockDivider),
            ("output_mode", PWMOutputMode),
        )
        for name, enum_type in enum_fields:
            value = getattr(self, name)
            if not isinstance(value, enum_type):
                raise TypeError(f"{name} must be a {enum_type.__name__}")
        for name in ("compare0", "compare1"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be an integer")
            if not 0 <= value <= COMPARE_REGISTER_MAX:
                raise ValueError(f"{name} must be between 0 and {COMPARE_REGISTER_MAX}")
        if self.timer_mode is not PWMTimerMode.STOP and self.compare0 == 0:
            raise ValueError("compare0 must be non-zero when the timer is running")


@dataclass(frozen=True)
class PWMFrequencyPlan:
    """Frequency calculation for TI's documented up-mode sample convention.

    The TI example computes CCR0 as integer(24 MHz / requested_frequency)
    with divider /1. This helper generalizes that calculation to the documented
    /1, /2, /4 and /8 clock dividers. It does not claim cycle-exact output
    frequency: CCR0 versus CCR0+1 behavior and output-mode edge cases still
    require DLL/firmware and waveform verification.
    """
    requested_frequency_hz: float
    clock_divider: PWMClockDivider
    compare0: int
    nominal_frequency_hz: float


def plan_up_mode_frequency(
    frequency_hz: float,
    clock_divider: PWMClockDivider = PWMClockDivider.DIV_1,
) -> PWMFrequencyPlan:
    """Plan CCR0 using the TI sample's integer-division convention.

    Raises ValueError for non-positive/non-finite frequencies and values that
    cannot be represented by the documented 16-bit compare register.
    """
    if not isinstance(clock_divider, PWMClockDivider):
        raise TypeError("clock_divider must be a PWMClockDivider")
    if isinstance(frequency_hz, bool) or not isinstance(frequency_hz, (int, float)):
        raise TypeError("frequency_hz must be a real number")
    try:
        requested = float(frequency_hz)
    except OverflowError as exc:
        raise ValueError("frequency_hz is outside the supported numeric range") from exc
    if not math.isfinite(requested) or requested <= 0:
        raise ValueError("frequency_hz must be finite and greater than zero")

    try:
        period_float = PWM_CLOCK_HZ / (requested * int(clock_divider))
    except (OverflowError, ZeroDivisionError):
        period_float = math.inf
    if not math.isfinite(period_float) or not 1 <= period_float <= COMPARE_REGISTER_MAX + 1:
        raise ValueError(
            f"requested frequency cannot be represented: calculated CCR0 is outside "
            f"the supported 1..{COMPARE_REGISTER_MAX} range"
        )
    period = int(period_float)
    if not 1 <= period <= COMPARE_REGISTER_MAX:
        raise ValueError(
            f"requested frequency cannot be represented: calculated CCR0 is outside "
            f"the supported 1..{COMPARE_REGISTER_MAX} range"
        )
    nominal = PWM_CLOCK_HZ / (int(clock_divider) * period)
    return PWMFrequencyPlan(requested, clock_divider, period, nominal)
