import math
import pytest

from usb2any.pwm import (
    PWMChannel, PWMClockDivider, PWMConfig, PWMOutputMode, PWMTimerMode,
    plan_up_mode_frequency,
)


def test_frequency_plan_matches_ti_sample_convention():
    plan = plan_up_mode_frequency(1_000)
    assert plan.compare0 == 24_000
    assert plan.nominal_frequency_hz == 1_000


@pytest.mark.parametrize(("divider", "expected"), [
    (PWMClockDivider.DIV_1, 24_000),
    (PWMClockDivider.DIV_2, 12_000),
    (PWMClockDivider.DIV_4, 6_000),
    (PWMClockDivider.DIV_8, 3_000),
])
def test_frequency_plan_dividers(divider, expected):
    assert plan_up_mode_frequency(1_000, divider).compare0 == expected


def test_frequency_plan_reports_integer_quantization():
    plan = plan_up_mode_frequency(997)
    assert plan.compare0 == int(24_000_000 / 997)
    assert plan.nominal_frequency_hz != plan.requested_frequency_hz


@pytest.mark.parametrize("frequency", [0, -1, math.inf, -math.inf, math.nan])
def test_frequency_plan_rejects_invalid_frequency(frequency):
    with pytest.raises(ValueError):
        plan_up_mode_frequency(frequency)


@pytest.mark.parametrize("frequency", [1, 24_000_001])
def test_frequency_plan_rejects_unrepresentable_period(frequency):
    with pytest.raises(ValueError, match="cannot be represented"):
        plan_up_mode_frequency(frequency)


def test_frequency_plan_rejects_extreme_underflow_without_overflowing():
    with pytest.raises(ValueError, match="cannot be represented"):
        plan_up_mode_frequency(5e-324)


def test_frequency_plan_rejects_oversized_integer_cleanly():
    with pytest.raises(ValueError, match="numeric range"):
        plan_up_mode_frequency(10 ** 1000)


def test_frequency_plan_rejects_bool_and_wrong_divider():
    with pytest.raises(TypeError):
        plan_up_mode_frequency(True)
    with pytest.raises(TypeError):
        plan_up_mode_frequency(1_000, 3)


def test_pwm_config_accepts_documented_register_values():
    config = PWMConfig(
        channel=PWMChannel.PWM0,
        timer_mode=PWMTimerMode.UP,
        clock_divider=PWMClockDivider.DIV_1,
        output_mode=PWMOutputMode.MODE_7,
        compare0=24_000,
        compare1=12_000,
    )
    assert config.compare0 == 24_000


@pytest.mark.parametrize("value", [-1, 65_536, 1.5, True])
def test_pwm_config_rejects_invalid_compare_registers(value):
    with pytest.raises((TypeError, ValueError)):
        PWMConfig(PWMChannel.PWM0, PWMTimerMode.UP, PWMClockDivider.DIV_1,
                  PWMOutputMode.MODE_0, value, 0)


def test_pwm_config_requires_typed_enums():
    with pytest.raises(TypeError, match="channel"):
        PWMConfig(0, PWMTimerMode.UP, PWMClockDivider.DIV_1,
                  PWMOutputMode.MODE_0, 100, 50)


def test_running_timer_requires_nonzero_period():
    with pytest.raises(ValueError, match="compare0"):
        PWMConfig(PWMChannel.PWM0, PWMTimerMode.UP, PWMClockDivider.DIV_1,
                  PWMOutputMode.MODE_0, 0, 0)


def test_stopped_timer_may_have_zero_period():
    PWMConfig(PWMChannel.PWM0, PWMTimerMode.STOP, PWMClockDivider.DIV_1,
              PWMOutputMode.MODE_0, 0, 0)
