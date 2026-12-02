# Task: USB2ANY μWire interface

**GitHub issue:** #9
**Parent roadmap:** #4
**Status:** Not started

## Goal
Implement μWire (Microwire) as a distinct protocol, not an undocumented alias for SPI or 1-Wire.

## Investigation
- Confirm TI's exact meaning of μWire in this adapter and the supported target protocol modes.
- Establish command IDs, payload layout, clocking, chip-select behavior, word sizes, bit/word ordering, timing, and firmware scope.
- Determine whether shared SPI internals can be reused without losing μWire-specific semantics.

## Implementation
- Add a clearly named API and protocol-specific documentation.
- Add injectable-transport tests for encoding, ordering, chip-select sequencing, boundaries, malformed replies, and errors.
- Add an example only after transaction semantics and electrical requirements are established.
- Update README support matrix and protocol notes.

## Acceptance criteria
- Protocol identity and semantics evidenced before implementation; no assumption that μWire equals generic SPI.
- Full unit suite passes; hardware/firmware evidence recorded separately.
- Dedicated PR references #9 and #4 only.