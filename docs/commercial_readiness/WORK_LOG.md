# Campaign work log

## 2026-12-07 — Executed API contract and local evaluation workflow

- Documented Rust/Python/CLI conventions, actual result schemas, legacy error
  limits, batch schema failure behavior, GIL/JSON transport and compatibility in
  API_CONTRACT. No invented zero-copy NumPy input or uniform typed error claim.
- Added a standard-library evaluation adapter with bounded chunks/line reads,
  native batch fallback for schema failures, ordered errors, explicit unmet
  certificates, per-radius failure handling, incremental JSONL and local resource
  reports. Core algorithms and public APIs are unchanged.
- Eight real-wheel validation workflows pass, covering mixed valid/malformed
  schemas/geometries, duplicate identities, thread/chunk ordering, empty input,
  oversized/invalid-UTF-8 lines, nonfinite values, duplicate radii and numerical
  failures. The outer run-summary filename collided with the controller's result
  filename after successful execution; its intact local receipt was retained as
  evaluation_validation_check.json. No failed calculation was hidden or rerun
  merely to replace that runner error.
- Six executed examples cover single molecules, file batches, explicit metal
  geometry, supplied-weight ensembles, external electronic extraction and feature
  matrices. Original synthetic inputs avoid imported molecular-dataset rights.
  A fresh PBE/STO-3G PH3 calculation supplies a real minimal parser fixture, with
  fixed original coordinates and complete provenance, not a chemical-accuracy
  claim. The old /tmp QC environment was absent; its failed attempt is retained
  and a new local PySCF 2.15.1 environment performed the calculation.
- Rebuilt production electronic observers. All 4,126 raw-file comparisons across
  60 original xTB results pass against fresh extraction. Seven canonical exports
  again yield six accepted/one intentionally rejected response. The portable
  archive verifies 3,153 members and all 85 integrated requests exactly, excluding
  explicitly diagnostic *_seconds fields only.
- Check receipts now snapshot executable Python/shell controllers in addition to
  hashing them, preserving uncommitted experiments across later corrections.
- Native/instrumented benchmark executables are built for the next industrial
  measurement phase. No new throughput claim is inferred from smoke timings.

## 2026-12-07 — Dependency remediation and security/licensing audit

- Dated RustSec scan found two serde_json and two PyO3 advisories. Updated only
  serde_json to 1.0.157 and PyO3/internal crates to 0.29.0, with minimum manifest
  constraints and refreshed original third-party notices. Both lock audits now
  report zero findings; cargo-deny license/source/bans checks pass with explained
  duplicate-syn/local-path/unused-allowance warnings retained.
- Added a separately hashed replay controller that changes only the observer's
  serde_json package pin/checksum and retains the original dependency equality
  check. Sealed helpers, observations and private scientific adapter remain
  unchanged. Patched source again reproduces all 128,021 outputs exactly.
- All-feature Rust: 418 passed. Actual Rust 1.85 production CLI: 182 passed;
  Python binding also checks on Rust 1.85. Strict Rust and binding Clippy pass.
  Fresh production/research wheels each pass 74 Python tests offline, with no
  optional-package smoke first. Wheel SBOM and package contents preserved.
- Parser fuzzing found no crash in 775,466 initial diagnostic and 572,842
  production-dependency-aligned executions. Starting mutation corpora were not
  frozen, so exact-count reproducibility is explicitly limited. Final 4,803-file
  corpus archived locally with hashes; harness/locks committed separately from
  production dependencies.
- Four adversarial parser witnesses pass Miri. Initial setup ran out of system
  partition space; a workspace-local toolchain/cache succeeded without removing
  unrelated files. Memcheck synthetic CLI smoke: zero errors/lost bytes, 706
  bytes reachable. Network syscall trace: none in this tested CLI calculation.
- Audited research/optional Python dependencies separately. The historical
  27-package research environment yielded 47 advisory records in certifi, Pillow
  and urllib3 (including duplicate/alias records). Updated only those three
  research-lock versions and installed a separate environment, leaving the
  historical one intact. New 27-package environment and 11-package optional
  wheel-test environment report zero findings. Every locked ablation scientific
  result reproduces exactly in the patched Python 3.13.14 environment.
- Added SECURITY_AUDIT and LICENSE_AUDIT with exact scope and remaining limits.
  MIT/Apache terms unchanged. Generic Cargo package listing includes research
  topology fixtures, so that source distribution is not commercially cleared.
  Imported research archives and unclear/noncommercial dataset rights remain
  excluded from future evaluation artifacts. Ownership/permission/legal review
  and explicit distribution authorization remain unresolved release conditions.
- Campaign continues with production API/docs, bounded local evaluation,
  industrial workloads/profiling, platform/clean-environment checks, customer
  value and the final evidence-backed readiness assessment.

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

## 2026-12-07 — Feature consolidation

- Added `FEATURE_AUDIT.md` and a reproducible ledger of all 480 frozen public
  declaration records, Python exports and thirteen CLI operations. No unjustified
  public deletion; research evidence stays at its reproducible historical paths.
- Added `cli` / `research` Cargo boundaries. Existing Rust defaults retain both;
  production library consumers disable defaults, production CLI selects `cli`,
  normal Python wheels disable both. Research Python explicitly enables its
  existing domain function; the normal wheel retains a clear unsupported-feature
  error and migration instructions.
- Production library/CLI tests pass 140/172; full compatibility passes 407.
  Fresh offline production and research Python installs each pass 74 tests,
  including zero-heavy-dependency smoke calculations before optional adapters.
- Strict production/all-feature Clippy and formatting pass. Added production
  feature selections to CI, without pushing or running remote workflows.
- `CONSOLIDATION.md` records dependency counts, binary/module sizes, real RSS and
  twenty identical-output diagnostic trials. No runtime acceleration claim.
- Preserved all failed configuration/runner attempts. The diagnostic controller
  completed but its wrapper refused a colliding summary name; raw measurements
  are intact. Check runner now preserves local start/final provenance receipts.
- Initial wheel inspection found cache bytecode and missing bundled license
  texts. These wheels are diagnostic only; packaging cleanup and license review
  are required before the final evaluation bundle.
- Full historical replay is running from a fresh source snapshot. First build
  exposed Cargo's inference of absent test/example targets in the minimal replay
  archive; explicit paths fix this without touching the sealed oracle helpers.
  A prematurely started observation command correctly failed before the build
  manifest existed. Both failed attempts remain recorded. Wait for the build
  receipt before starting another observation.
- Minimum-Rust production testing has also been started. Final broad regression,
  numerical assurance, electronic ablation, industrial scale measurements,
  security/licensing, clean packaging, specification and final report remain
  required campaign work; this is not a readiness declaration.

## 2026-12-07 — Historical replay and wheel contents

- Fresh `historical_build_v2` and `historical_observations_v2` reproduce all
  128,021 responses across thirteen lanes exactly; `results/historical_exact.json`
  retains every lane hash and zero differences. Oracle helpers/fixtures unchanged.
- Actual Rust 1.85 production CLI passes 172 tests (`consolidation_msrv.json`).
- Removed bytecode caches from wheel packaging and included unchanged StericX
  license texts, cached dependency notices and the generated CycloneDX SBOM.
  `collect_licenses.py` inventories 51 unique external packages without changing
  license terms or inferring redistribution clearance. Root crate includes notices.
- Clean wheel validation checks contents and fresh offline installs. Earlier
  diagnostic wheels are retained, not overwritten or distributed.
- Next implementation audit: `src/output.rs` still writes through predictable
  `.tmp` siblings, which can follow an existing symlink or collide across writers.
  Reproduce with synthetic local files before correcting; preserve output bytes.
- Remaining major phases: authoritative science/API specifications, discrepancy
  register, independent numerical/property validation, electronic-panel ablation,
  industrial evaluation/benchmarks, practical security/supply-chain and licensing
  audits, clean source/distribution reproduction, claims/value/use-case reports,
  final broad regression and candid final readiness assessment.

## 2026-12-07 — Atomic output security/reliability

- Reproduced all three output-writer defects before remediation: an existing
  predictable `.tmp` symlink overwrote an unrelated synthetic file, failed CSV
  serialization left partial output, and concurrent writers collided. Failure
  evidence is `results/atomic_output_before.json` and its preserved raw log.
- Shared writers now reserve a same-directory temporary using `create_new`,
  bounded collision retries and a per-process atomic counter. A guard closes and
  removes only its own unfinished temporary; successful rename disarms cleanup.
  JSON/text/CSV contents and descriptor calculations are unchanged. No unsafe
  code or dependency added; process umask still controls output permissions.
- All three witnesses pass (`atomic_output_after.json`); full all-feature Rust
  regression passes 410 tests (`atomic_output_regression.json`) and strict Clippy
  passes (`atomic_output_clippy.json`). This is per-file atomic replacement, not
  a transaction across a table and manifest, a power-loss durability guarantee,
  or cleanup after uncatchable process termination. Those limits must remain in
  the final security/API documentation.
- Recovered the exact Sonogashira panel for the next controlled ablation:
  spatial HOMO, spatial LUMO and donor GFN2 atomic charge, plus the common
  substrate oxidative-addition covariate. Original 390-row dataset, panels,
  predictions and prefit lock are in `.stericx/coordination_electronics/models_v1`.
  No ablation models have yet been fit in this campaign.

Completion is assessed in `FINAL_REPORT.md` after implementation and verification;
this log is not a declaration of readiness.

## 2026-12-07 — Locked electronic ablation and external-data feasibility

- Committed protocol `a818928a` before fitting. Reproduced all 1,170 predictions
  across full electronic, three-feature steric and covariate-only controls with
  zero difference. Ran all seven subsets, covariate removal, fixed-alpha and
  sixteen whole-ligand deletion sensitivities; all results retained.
- HOMO is the dominant ligand signal; removing the substrate covariate harms
  performance. Two benzyl-ligand deletions raise RMSE to about 1.4. No reaction
  prediction capability or significance claim is promoted into production.
- Added `EXPERIMENTAL_EVIDENCE.md` with original negative outcomes and mapping/
  stereochemistry limitations. Located and locally verified a new public ORD
  C–N dataset: 50,688 unique IDs, source LFS hash matches. This is a file/identity
  feasibility audit, not a chemical mapping or external prediction validation.
  Source terms retained; dataset excluded from candidate distributions.

## 2026-12-07 — Scientific specification and numerical assurance

- Added authoritative production definitions, radius/unit/center/frame/selection
  conventions and certificate assumptions in SCIENTIFIC_SPECIFICATION. Registered
  nineteen reference discrepancy families with evidence, classifications and
  migration/scope restrictions; no scientifically unjustified kernel change.
- Added a reproducible rational-cap/Machin-pi oracle: 256 cases across three
  certified methods (768 enclosures), seven extreme scales and seeded cases.
  Added deterministic rigid-motion/permutation/duplicate/sampling/regional tests.
  All pass; regeneration is byte-identical, strict targeted Clippy passes.
- Freshly built source observers rerun 1,248 regional and 936 profile analytical
  integrals with no invalid enclosure; all 72 selected scientific integration
  tests pass. Fresh eighteen-original-target replay succeeds without changes.
- Investigated the four 1e-8 regional failures up to 1,048,576 cells. All remain
  valid but budget-limited; separate 0.05/0.01 requests succeed, 0.001 at 262,144
  cells does not. Preserved all bounds, work, timing and false status. No target
  relaxation or convenience special case was used to claim original success.

## 2026-12-07 — Directory discovery reliability

- Reproduced a symlink cycle causing both database/search walkers to return the
  same synthetic coordinate file 41 times without an error. Preserved two failing
  witnesses (`directory_cycles_before`).
- Consolidated the duplicate walkers into one deterministic explicit-stack walk.
  Active-ancestor identity detects cycles; ordinary noncyclic aliases remain
  distinct paths, preserving compatibility. Matching special files fail instead
  of entering blocking coordinate reads. Broken links/discovery errors propagate.
- Tests cover both callers, ordinary aliases/order and special files. Production
  binary tests, full Rust regression and strict all-target Clippy pass. Traversal
  is not a sandbox against concurrent filesystem mutation or external symlinks.

## 2026-12-07 — Security, integration and local evaluation

- Patched serde_json/PyO3 and isolated research-environment advisories. Current
  native/wheel dependency audits pass against the frozen RustSec snapshot;
  Python scans pass for the new environments. The old research environment is
  preserved for reproduction. See SECURITY_AUDIT and its before/after receipts.
- Replayed all 128,021 historical outputs exactly after dependency updates;
  418 Rust tests and 74 tests in each Python variant pass. Bounded ASan fuzzing,
  targeted Miri, Memcheck and network-syscall checks are recorded with limits.
- LICENSE_AUDIT preserves existing terms, ownership questions and dataset
  exclusions. Generic source packages remain uncleared. API_CONTRACT specifies
  actual public schemas/defaults/error limitations; no zero-copy input claim.
- Added six executed local integration examples and a bounded ordered JSONL
  evaluator. Fresh portable electronic checks preserve 85 feature rows, audit
  seven canonical exports and independently pass 4,126 electronic comparisons.

## 2026-12-07 — Industrial diagnostics and bounded output optimization

- Sequential diagnostics cover 100/1,000/10,000/100,000 JSONL records, thread
  scaling, native stage/allocation measurements and one million repeated native
  calculations. Inputs are explicitly synthetic; quiet gates fail, so these
  results establish no new controlled competitor ratio. All thread-output
  fingerprints match. Memory samples plateau over the measured 100,000 rows.
- Separate Callgrind flamegraphs and Python profiles identify occupancy work in
  large geometries and significant output/JSON overhead in the Python workflow.
  Hardware counters remain unavailable. Instrumented instruction counts are not
  CPU time, cycles, IPC or measured cache behavior.
- Froze one buffer experiment before changing the evaluator. Four alternating
  pairs preserve every output byte; median 10,000-record wall time is
  2.983/2.244 s before/after, with equal paired median peak RSS. Write syscalls
  fall from 10,003 to 82 in separate traces. Accepted a fixed 1 MiB output buffer,
  still flushed after every bounded chunk. No scientific code changed.
- Eight adversarial workflows and the radius/1,000-conformer/SIGINT checks pass
  with the new buffer. Original radius equality checking incorrectly compared
  timing instrumentation; preserved failure/diagnostic rows show only
  elapsed/preparation seconds differ. Corrected checks require exact equality of
  every scientific field. Requested profile tolerances remain visibly unmet.
- A final measurement controller initially failed on a deliberately absent
  electronic input after its evaluation runs; retained its controller/logs and
  corrected optional-input handling. No engine result or fixture was changed.

## 2026-12-07 — Clean reproduction and final local assessment

- Restored committed source with fresh target directories and offline cached
  dependencies. The first restore omitted the 56-file historical conformer
  corpus required by one library test; preserved its failure, restored that
  local-only corpus and passed all 64 library tests without weakening assertions.
  The verification checkout is not a redistribution package.
- Clean Rust 1.85 CLI/library/consumer and clean Maturin wheel builds succeed.
  Six examples and eight adversarial workflows pass in fresh CPython 3.11–3.14
  environments with no optional scientific packages. The clean wheel then passes
  all 74 binding tests on 3.12 using an explicitly selected existing offline cache.
- Current Windows x86-64/macOS ARM64 cross-checks pass. Restricting a Unix-only
  test module removes a Windows import warning; `-Dwarnings` cross-check passes.
  No current non-Linux runtime claim follows. Final full Rust regression passes
  418 tests and strict all-feature/all-target Clippy passes.
- Current matched-volume preflight passes 840 ordered native/Morfeus/DBSTEP rows
  across five worker counts. The separate timing attempt refuses to run at
  0.3705 busy cores under the unchanged 0.15 threshold; zero timing samples.
- Added public-source use-case analysis, executable Amdahl/cost assumptions,
  production guide, platform matrix, claims register and FINAL_REPORT. Assessment
  is a commercial evaluation candidate, with ownership/distribution/customer
  and platform qualification gates explicitly unresolved.
- The first explicit-allowlist local evaluation archive passes extraction/hash
  checks, fresh offline installation, examples, adversarial checks, 100-record
  evaluation and bundled CLI execution. A final archive refresh incorporates the
  completed internal claim status; neither archive is externally distributed.
