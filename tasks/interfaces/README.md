# Missing USB2ANY interfaces — implementation task breakdown

This directory tracks the interfaces absent from the current Python driver. Each interface has its own GitHub issue and must be delivered in its own implementation PR. The PRs are intentionally not pre-created as empty code changes: each implementation PR should be opened when its protocol investigation and code are ready for review.

## Parent roadmap
- [#4 — Implement missing USB2ANY interfaces one by one](https://github.com/ami3go/usb2any-python/issues/4)

## Individual tasks
| Order | Interface | Task document | GitHub issue | Delivery rule |
|---:|---|---|---:|---|
| 1 | PWM | [pwm.md](pwm.md) | [#5](https://github.com/ami3go/usb2any-python/issues/5) | One implementation PR |
| 2 | ADC | [adc.md](adc.md) | [#6](https://github.com/ami3go/usb2any-python/issues/6) | One implementation PR |
| 3 | DAC | [dac.md](dac.md) | [#7](https://github.com/ami3go/usb2any-python/issues/7) | One implementation PR |
| 4 | 1-Wire | [onewire.md](onewire.md) | [#8](https://github.com/ami3go/usb2any-python/issues/8) | One implementation PR |
| 5 | μWire | [uwire.md](uwire.md) | [#9](https://github.com/ami3go/usb2any-python/issues/9) | One implementation PR |
| 6 | RFFE | [rffe.md](rffe.md) | [#10](https://github.com/ami3go/usb2any-python/issues/10) | Feasibility gate, then one implementation PR if supported |

## Common rules
- Establish protocol evidence before implementing; do not guess command IDs, payloads, units, timing, channel mappings, or electrical limits.
- Every implementation PR must be isolated to one interface and reference its individual issue plus parent issue #4.
- Include typed API, injectable-transport tests, safe runnable example, protocol documentation, README support-matrix update, and verification status.
- Run the full test suite and CI. Report protocol decoding, command acceptance, and real hardware verification as separate evidence levels.
- Never claim physical hardware validation unless it was actually performed.
- Merge one interface PR before starting the next, unless a documented dependency justifies a different order.

## Suggested sequence
PWM → ADC → DAC → 1-Wire → μWire → RFFE feasibility. This is a planning order only; protocol evidence and firmware support determine whether an interface can be implemented.
