# Security and offline-operation audit

Audit date: 2026-12-07. This is a local source, dependency and adversarial-input
review, not a penetration test or a guarantee of vulnerability-free software.
The supported evaluation boundary is the native production library/CLI and
normal Python wheel described in [PRODUCT_BOUNDARY.md](PRODUCT_BOUNDARY.md).
Research tools, third-party quantum solvers and hosted deployments have separate
attack surfaces. No molecular data was sent to an advisory service: only public
package identities were queried. No host security settings were relaxed.

## Findings and remediation

| Finding | Evidence and affected scope | Action / residual risk |
|---|---|---|
| Untrusted XYZ atom count could request impossible capacity; SDF count arithmetic could overflow | Four before-failing witnesses in `tests/input_resource_limits.rs`; small malformed inputs reached allocation/index hazards | Commit `6dd72f6f` bounds reservation by actual input bytes and checks remaining records without overflowing. Valid parsing unchanged; application-level size/time quotas still needed. |
| Predictable output `.tmp` could overwrite a symlink target, collide across writers or remain after failed serialization | Three before-failing witnesses retained with the output checks | Commit `4c61a35b` uses exclusive creation of unique sibling files and owned-temp cleanup. Per-file rename is atomic on the tested filesystem; no multi-file transaction, fsync durability, or SIGKILL cleanup guarantee. |
| Directory traversal could follow a cyclic symlink repeatedly and silently duplicate molecules | Both database/search callers returned 41 copies in the minimal before case | Commit `2ea12e98` shares deterministic iterative traversal, rejects active-ancestor cycles and matching nonregular files, and propagates discovery errors. Ordinary aliases remain separate inputs. This is not a filesystem sandbox against concurrent mutation or links outside a supplied directory. |
| `serde_json` 1.0.151 matched two RustSec advisories | RUSTSEC-2026-0649 / -0650, raw-value validation and nesting-limit bypass | Both manifests now require at least 1.0.157; both locks pin 1.0.157. `raw_value` is absent from current production features, but a downstream crate can unify features. No advisory suppression. |
| PyO3 0.28.2 matched two RustSec advisories | RUSTSEC-2026-0176 / -0177, iterator arithmetic and missing closure `Sync` bound | Python pins patched PyO3 0.29.0 and matching internal crates. Current bindings do not call the reported iterator/closure APIs; updating removes exposure to those known library defects. Python public APIs unchanged. |
| Historical Python research environment contains vulnerable dependencies | pip-audit reports 47 advisory records across certifi 2026.7.22, Pillow 12.3.0 and urllib3 2.7.0; aliases/duplicate records mean this is not 47 independent defects | Research `uv.lock` updates only those three package versions to certifi 2026.11.20, Pillow 13.0.0 and urllib3 2.8.0. Install into a separate environment. The historical `.venv` is preserved for sealed local reproduction and must not be used for new network/untrusted-image workflows. None is a mandatory normal-wheel runtime dependency. |

The four RustSec records and original/post-patch reports are retained under
[`results/security/`](results/security/). PyO3's upstream descriptions identify
the affected APIs and patched version:
[iterator advisory](https://rustsec.org/advisories/RUSTSEC-2026-0176.html),
[closure advisory](https://rustsec.org/advisories/RUSTSEC-2026-0177.html).
The local RustSec snapshot also preserves the December 6 serde_json advisories,
including their reproducer and upstream issue links.

## Dependency and license screening

- cargo-audit **0.23.0**, RustSec commit
  `3fb8d8a3cefedbe6f98a6ecea0b2af55080e800b`, 1,627 advisory records,
  last update 2026-12-07 14:59:19 +01:00. Root and Python locks pass after patching:
  zero known vulnerabilities and empty warnings in these two reports. This is a
  dated database result, not an evergreen assertion or exploitability proof.
- cargo-deny **0.22.3**, all features and all target dependencies, locked/offline,
  checks licenses, dependency bans and registry origins. Both graphs pass the
  campaign's [screening policy](deny.toml). Warnings are retained: two `syn` major
  versions required by upstream derive macros; Python's local path dependency has
  no registry version; the shared LLVM-exception allowance is unused in the root
  graph. No unknown registry or Git dependency is admitted.
- pip-audit **2.10.1** checks explicit installed public versions through PyPI's
  advisory API. The fresh optional Python adapter/test environment has 11 audited
  packages and no reported vulnerabilities. The historical research environment
  has 27 packages; the separate patched 27-package environment also reports zero
  vulnerabilities. The locked ablation, controls, correlations, influence and
  ligand-deletion results reproduce exactly in that environment on Python 3.13.14.
  The before/after inventories and follow-up reports are saved.
  Optional environments are not bundled in the normal wheel. Requirements,
  package license metadata and license-file hashes accompany each scan.
- The production wheel contains a generated CycloneDX SBOM. Its copied audit
  artifact lists 33 dependency components (including `steric_x`; root Python
  package identity is in metadata). Build/target dependencies can appear even
  when not dynamically linked at runtime. Native root/Python license graphs and
  original license texts are separately recorded by `collect_licenses.py`.

`pip-audit` queries published advisories; it is not a malware scanner. The audit
does not exercise dependency installation hooks from arbitrary repositories.
[Tool scope and options](https://pypi.org/project/pip-audit/).
See [LICENSE_AUDIT.md](LICENSE_AUDIT.md) for ownership and redistribution questions;
a license-policy pass is not legal clearance.

## Runtime and numerical checks

| Check | Fresh result and scope |
|---|---|
| Full compatibility Rust tests | **418 passed**, patched lock, all features |
| Minimum supported Rust | **182 passed** on actual Rust 1.85.0, production CLI feature set |
| Strict Clippy | All features and targets, `-D warnings`, passed |
| Python | Fresh production and research wheels each pass **74 tests**; offline local install and no-optional-dependency smoke precede adapter tests |
| Historical science | All **128,021** frozen outputs across 13 lanes exactly reproduced after the dependency patches; zero differences |
| LibFuzzer + AddressSanitizer | cargo-fuzz 0.13.2, nightly 1.99.0, seven parsing entry paths, UTF-8 inputs up to 4,096 bytes, seed 20261207, 60-second requested budget, 1,024 MiB RSS limit, two-second per-input timeout. Initial fresh-resolution diagnostic: 775,466 runs; production-aligned dependency run: 572,842; no crash or sanitizer finding. |
| Miri | Nightly 2026-07-17, four adversarial count/parser tests passed. This does not validate every SIMD or FFI path. Initial setup failed for lack of system-partition space; a separately installed toolchain/cache on the workspace drive succeeded. |
| Valgrind Memcheck 3.26.0 | Production CLI with synthetic four-atom input: zero errors, zero definite/indirect/possible lost bytes; **706 bytes still reachable**. 506 allocations, 675,129 requested bytes. This is one finite smoke workflow, not a process-lifetime leak proof. |
| Network syscall observation | `strace` 6.19 on the same CLI calculation records no network syscall. Result bytes equal the Memcheck run. This is workload-specific observation. A user-network-namespace attempt was denied by the host, so no namespace-isolation claim is made. |

Fuzz harness and lock are in [`fuzz/`](fuzz/). Its 22 shared registry package
identities match the patched root lock; fuzz-only tools are outside production.
Initial and later diagnostic fuzz runs share an evolving local corpus. Their
exact starting mutation corpus was not archived, so a fixed random seed alone
does not reproduce their exact execution counts. The final corpus and full logs
remain local; this limitation is not hidden as exhaustive fuzz coverage.

Historical scientific adapters pinned serde_json 1.0.151. The separately hashed
[`replay_patched_dependencies.py`](replay_patched_dependencies.py) explicitly
advances only that adapter package's version/checksum, checks its other package
fields, and retains the original full dependency-equality check. Sealed helpers,
private observer code, requests and scientific reference outputs are unchanged.
[`historical_exact.json`](results/security/historical_exact.json) records all lane
hashes. Replay is preservation evidence, not new independent chemical validation.

## Input boundaries and remaining hardening limits

The Rust core has no external-command or network client dependency. Coordinates,
Cube fields and electronic outputs are parsed as data, not executed. Public
parameter validation and typed/per-record failures protect supported high-level
paths; low-level index/preparation APIs retain documented caller preconditions.
Malformed files and NaN/infinity tests remain in the ordinary regression suites.

The core can still allocate substantial memory for valid but impractically large
grids, input strings, ensembles and requested output arrays. Arithmetic overflow
checks are not service-level quotas. A process that hosts untrusted uploads must
set byte/atom/grid/cell/time limits and isolate its filesystem privileges.
The existing Python batch interface materializes inputs and JSON transport; use
bounded chunks for large libraries. Certified cell budgets bound work but can
return unmet tolerance. No silent approximate-as-certified fallback is supported.

Production geometry retains existing guarded AVX2/POPCNT intrinsics and a scalar
fallback. The campaign adds no unsafe Rust. Optional research memory maps can be
invalidated by an external writer truncating the mapped file; keep such files
immutable and trusted. Profiling's allocator instrumentation and research model
SIMD are optional. Neither Miri's four tests nor the finite fuzz campaign proves
all unsafe/FFI code sound. No full line/branch-coverage percentage was measured.

## Privacy, files and offline use

Descriptor calculations need no account, telemetry endpoint, license server,
automatic download, or quantum-solver service. No telemetry/crash upload was
identified in production source or native bindings. The engine extracts supplied
electronic artifacts; it does not invoke a solver or upload those artifacts.

Local outputs can contain molecular coordinates, labels, source paths, energies,
features and parser context. Callers decide destinations and access permissions;
files follow the process umask, and redirected stderr may contain sensitive
context. Atomic replacement protects a single output update, not confidentiality.
Caller-owned logs, notebooks, caches and crash dumps require their own retention
policy. Tests use synthetic/public research inputs, never customer structures.

Research acquisition scripts deliberately download public structures, literature
and reference packages; optional solver controllers execute locally installed
software. Cargo/uv/maturin acquisition, advisory checks and browser research use
the network during preparation. They are not requirements for installed core
calculations. An offline source build needs a prefilled Cargo cache or a reviewed
vendored bundle; `--offline` does not conjure missing dependencies. Wheel install
needs a compatible interpreter and the local wheel. No continuous-online license
enforcement has been added.

## Reproduction and release conditions

Unique `run_check.py` receipts preserve commands, tested source-file hashes,
return codes, elapsed time, resource logs and log hashes. Raw logs are under
`.stericx/commercial_readiness/checks/`; compact findings are committed under
`results/security/`. Re-run current advisories before any future distribution.
Use the commands in `cargo_audit_*_patched.json`, `cargo_deny_*.json`,
`parser_fuzz_patched.json`, `isolated_miri_parser_counts.json`,
`security_memcheck_cli.json` and `security_replay_*.json`.

Open limits: no independent external penetration test; Linux-only runtime security
checks here; finite malformed-input/fuzz coverage; no OS-enforced sandbox test;
no supported arbitrary-size hostile service; no proof against all races or all
third-party defects. Old frozen executables/environments retain their historical
dependencies and are evidence artifacts, not distribution candidates. Licensing
clearance and customer validation remain separate blockers to commercial release.
