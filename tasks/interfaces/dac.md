# Task: USB2ANY DAC interface

**GitHub issue:** #7
**Parent roadmap:** #4
**Status:** Not started

## Goal
Implement controlled DAC output with rigorously documented code-to-voltage behavior.

## Investigation
- Establish channels, command IDs, payload schema, code width, reference, output range, scaling, latch/update behavior, startup/reset state, and firmware support.
- Verify electrical limits and load constraints from authoritative sources.

## Implementation
- Add typed raw-code API and voltage helpers only where reference/range are established.
- Validate inputs before sending commands.
- Add injectable-transport tests for encoding, scaling, boundaries, invalid inputs, errors, and transport failures.
- Add an example requiring explicit output selection; no output changes on import.
- Update protocol notes and README support matrix.

## Acceptance criteria
- No guessed command fields, voltage references, ranges, or pin mappings.
- Document output state at connect/reset and update semantics.
- Full unit suite passes; firmware and hardware evidence recorded separately.
- Dedicated PR references #7 and #4 only.