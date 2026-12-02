# Task: USB2ANY PWM interface

**GitHub issue:** #5
**Parent roadmap:** #4
**Status:** Not started

## Goal
Implement PWM support as a dedicated, independently reviewable feature.

## Investigation
- Identify PWM command IDs and exact payload schema from TI source, firmware analysis, captures, or controlled hardware experiments.
- Establish channels and physical pin mapping.
- Establish frequency/period limits, duty-cycle units/resolution, polarity, output enable/disable, startup/reset behavior, and firmware compatibility.
- Record evidence and distinguish confirmed facts from hypotheses.

## Implementation
- Add a typed public API consistent with current package conventions.
- Validate channel, frequency, duty cycle, polarity, and mode before transport I/O.
- Add injectable-transport tests for exact payloads, limits, malformed replies, status errors, and transport failures.
- Add a safe runnable example; no output activation on import.
- Update protocol notes and README support/verification matrix.

## Acceptance criteria
- No guessed protocol fields or electrical limits.
- Full unit suite passes.
- Example and API docs included.
- Firmware versions and hardware verification are explicitly recorded.
- Dedicated PR references #5 and #4; no other interface is bundled.

## Safety
Verify connector pinout and load compatibility before enabling a PWM output. State only electrically verified limits.