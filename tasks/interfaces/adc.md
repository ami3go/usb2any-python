# Task: USB2ANY ADC interface

**GitHub issue:** #6
**Parent roadmap:** #4
**Status:** Not started

## Goal
Implement ADC input acquisition with unambiguous raw-count and engineering-unit semantics.

## Investigation
- Establish channel count/mapping, command IDs, request/response layouts, trigger/readiness behavior, resolution, reference voltage, input range, calibration, and firmware compatibility.
- Identify whether conversions are continuous, one-shot, or cached.
- Record evidence for every constant and conversion formula.

## Implementation
- Add a typed API exposing raw counts; expose voltage conversion only when reference/range/calibration are supported by evidence.
- Define timeout and no-sample behavior.
- Add injectable-transport tests for payloads, parsing, scaling, boundaries, malformed replies, status errors, and transport failures.
- Add a safe ADC example and update protocol notes/README matrix.

## Acceptance criteria
- No guessed ADC resolution, reference, channel map, or input ratings.
- Full unit suite passes.
- Hardware/firmware verification status is explicit.
- Dedicated PR references #6 and #4 only.