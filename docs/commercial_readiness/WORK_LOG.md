# Campaign work log

## 2026-12-07 — Baseline and audit

- Created an active integrated campaign and froze all incoming tracked content.
- Recovered the December 7 controlled source seal and inspected later maintenance
  changes. No reset or historical evidence modification.
- Inventoried Rust/Python/CLI surfaces, dependencies, callers and prior campaign
  reports. Existing default library exposes research regression/domain modules.
- Started the unchanged all-feature Rust regression before implementation.
- Identified an XYZ atom-count allocation hazard for adversarial small inputs;
  preparing a bounded-input regression and compatible parser correction.
- Initial unrelated `docs/media/` files remain protected.

## 2026-12-07 — Resumed parser hardening

- Recovered baseline commit `4bc23315`; no implementation work from the previous
  session was left uncommitted. The baseline all-feature test receipt passed.
- Reproduced four count-field regressions before changing production code:
  XYZ capacity overflow, SDF atom/bond boundary overflow, and an XYZ ensemble
  panic that lost recoverable per-record handling. Preserved the failing receipt
  `results/parser_counts_before.json` and its raw local log.
- Bounded XYZ reservation by actual input bytes and made SDF boundary checks
  subtraction-based after validating the header. Existing valid input parsing,
  numerical algorithms and error ordering remain unchanged. All four witnesses
  pass in `parser_counts_after.json`; the complete all-feature suite passes in
  `parser_full_rust.json` (407 tests, including the four new witnesses).
- Next: classify every public declaration and CLI operation, isolate research
  modules in opt-in production builds, and measure build/dependency/package
  effects. Default legacy Rust callers must retain their existing feature set;
  any Python research-only capability change requires explicit migration notes.

Completion is assessed in `FINAL_REPORT.md` after implementation and verification;
this log is not a declaration of readiness.
