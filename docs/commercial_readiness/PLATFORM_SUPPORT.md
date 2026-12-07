# Platform validation matrix

This matrix describes the current local evaluation candidate, not a promise
based on compiler target names or older release artifacts. Source crate 0.3.0 and
Python 0.4.0rc1 retain their development versions. All current runtime evidence
comes from one Linux x86-64 host; no current remote CI was published or executed.

| Platform / interpreter | Current evidence | Supported statement / remaining work |
|---|---|---|
| Linux x86-64, glibc host | Full Rust regression, MSRV tests, Python binding tests, clean source/CLI/wheel builds, installed examples, stress/performance and offline checks | Local evaluation runtime validated under the recorded environment; not every Linux distribution or CPU |
| CPython 3.11.15 / Linux x86-64 | Fresh clean-built abi3 wheel, isolated no-dependency install, six asserted examples and eight adversarial evaluator workflows | Actual smoke/integration execution; full optional-adapter test suite is separately recorded for Python 3.12 |
| CPython 3.12.13 / Linux x86-64 | Same clean installation/examples/evaluator checks, plus full 74-test production/research binding suites on patched wheels | Primary complete binding-suite environment |
| CPython 3.13.14 / Linux x86-64 | Fresh clean-built wheel, no-dependency install, six examples/eight evaluator workflows | Actual runtime integration evidence; not a blanket all-extension/ecosystem qualification |
| CPython 3.14.4 / Linux x86-64 | Same isolated clean-wheel examples/evaluator checks | Actual runtime integration evidence; ordinary CPython, not free-threaded Python qualification |
| Windows x86-64 MSVC | Rust 1.98.1 `cargo check`, no defaults + CLI, all targets, offline locked graph; final check treats warnings as errors | Type-check/cross-compile analysis only. No current linked executable, wheel or Windows runtime validation |
| macOS ARM64 | Rust 1.98.1 `cargo check`, no defaults + CLI, all targets, offline locked graph | Type-check only; no current linked artifact, wheel, signing/notarization or ARM hardware execution |
| macOS x86-64 | No current target/runtime environment exercised | Unvalidated for this candidate; do not advertise support |
| Linux ARM64 / musl | Older campaign records QEMU execution of 362 tests | Historical evidence only, not a current native-hardware or current-wheel claim |

The [clean reproduction receipt](results/clean_reproduction_receipt.json) records
26 successful commands, restored source commit `4af3fd3e`, tool invocations and
artifact hashes. The process uses fresh source/targets/Python environments on the
same host, with existing toolchains and Cargo/uv caches **offline**. It is not an
independently administered machine or a freshly provisioned air-gapped OS.

## Rust, Python and CPU requirements

The declared minimum Rust version is **1.85**, required by the 2024 edition.
Actual Rust 1.85 production tests pass, including the separate clean checkout's
64 library tests, native CLI build and external Rust consumer. All-feature
testing and strict Clippy are also recorded on the current stable toolchain.
The two non-Linux target checks use an installed **1.98.1** toolchain; they do
not independently establish MSRV behavior on those operating systems.

The wheel uses **abi3-py311** and declares Python **>=3.11,<3.15**. Its actual
host-built tag is `cp311-abi3-manylinux_2_35_x86_64`: do not relabel it to claim
older glibc compatibility. A user installing a compatible local wheel needs no
Rust compiler or mandatory Python scientific dependencies. Source builds require
Maturin, the Rust toolchain and native dependencies; an offline build requires
their existing caches. Optional NumPy/pandas/RDKit adapters have their own
interpreter/platform compatibility and packaging obligations.

Portable scalar implementations remain available. x86 SIMD paths use runtime
CPU feature checks and architecture guards; existing scalar/SIMD equivalence
tests and historical exact replay protect specified inputs. Actual current
measurements use a Ryzen 5 5600G with AVX2. This campaign does not claim current
runtime testing on every non-AVX2 machine, ARM platform or floating-point mode.
Cross-platform/compiler floating-point differences require appropriate comparison
policy; one host's exact-output replay is not a universal bit-identity guarantee.

## Preserved failures and migration limits

The first clean-source restore intentionally omitted general research data, but
one historical library test reads `data/conformers`. It failed with a missing
directory (63 tests passed, one failed). The revised **local-only verification
checkout** restores those 56 tracked conformer files and passes all 64 tests.
The test was not skipped and its assertion/fixtures were not changed. Those
historical molecular files remain excluded from commercial evaluation bundles;
the generic source-package test-data/rights issue remains in LICENSE_AUDIT.

The first Windows check passed with an unused test-module import warning because
the module's functions were Unix-only. Restricting that module to Unix test
builds removes the warning; the repeated cross-check with `-Dwarnings` passes.
This changes test compilation only, not production or scientific behavior.

Older CI matrices and earlier multi-platform wheels remain historical evidence
in their original campaign directories. They must not be presented as testing
this security-patched/evaluation artifact. Before a supported customer pilot on
Windows/macOS, produce current platform artifacts, execute the scientific and
binding suites there, verify installation/uninstallation and file semantics,
and record the actual environment and errors.
