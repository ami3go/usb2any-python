# Task: USB2ANY 1-Wire interface

**GitHub issue:** #8
**Parent roadmap:** #4
**Status:** Not started

## Goal
Implement the adapter's 1-Wire interface, preserving timing-sensitive bus semantics.

## Investigation
- Establish reset/presence, bit/byte read/write, speed modes, timing, and strong-pull-up support (if any).
- Determine whether ROM search/match/skip and overdrive are adapter commands or host-composed operations.
- Establish bus pin mapping and pull-up/electrical requirements.

## Implementation
- Add typed APIs for only evidenced operations.
- Ensure timing-critical work is performed by firmware where required; do not claim deterministic host timing.
- Add injectable-transport tests for payloads, parsing, presence/no-presence, boundaries, malformed replies, and errors.
- Add a safe example for a known device or scan only if scan semantics are verified.
- Update README and protocol notes.

## Acceptance criteria
- No inferred support for ROM search, overdrive, or strong pull-up.
- Full unit suite passes; hardware test record identifies device, wiring, firmware, and observed result.
- Dedicated PR references #8 and #4 only.