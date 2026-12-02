"""Calculate a PWM register plan without connecting to USB2ANY.

This is a planning example only. It does not configure or drive adapter pins.
"""
from usb2any.pwm import PWMClockDivider, plan_up_mode_frequency

plan = plan_up_mode_frequency(1_000, PWMClockDivider.DIV_1)
print(f"Requested frequency: {plan.requested_frequency_hz:g} Hz")
print(f"TI sample-convention CCR0: {plan.compare0}")
print(f"Nominal frequency: {plan.nominal_frequency_hz:.6f} Hz")
print("No USB command was sent; waveform timing still needs hardware verification.")
