# Production boundary and migration

StericX is a molecular descriptor and featurization engine. The production
library includes geometric descriptors, explicit metal/ligand geometry,
conformer statistics, provenance-validated electronic extraction, feature
assembly, and numerical error/status reporting. The Python integration uses
the same Rust algorithms. External solvers supply quantum-chemical results.

## Build choices

| Build | Command / dependency | Included boundary |
|---|---|---|
| Production Rust library | `steric_x = { version = "0.3", default-features = false }` (local development uses `path`) | Descriptors, ensembles, electronic extraction and established Eyring helpers; no CLI, model/domain or sigpack modules |
| Production CLI | `cargo build --release --locked --no-default-features --features cli` | Production library plus descriptors, db build, descriptive search/compare and Eyring simulate |
| Legacy-compatible Rust/CLI | Existing `cargo build --release --locked`; defaults are `cli,research` | Existing public modules and commands retained |
| Production Python | From `python/`: `maturin build --release --locked --offline --out ../LOCAL_WHEELS` | Rust production library, typed Python wrappers and optional table/RDKit adapters |
| Research Python | Same command with `--features research` and a distinct output directory | Adds the existing feature-domain diagnostic and its native dependencies |

Both wheel variants retain package version 0.4.0rc1; never mix their files in one
directory or infer the build feature set from the version alone. Store hashes
and the build receipt. Nothing in these commands publishes or uploads a package.
`--offline` requires build dependencies to be cached already; it does not install
a missing Rust/Python toolchain. Local wheels are installed with `pip install
--no-index --no-deps PATH_TO_WHEEL` in the target environment.

Rust defaults deliberately preserve prior callers. A future change to defaults
would require a separately documented compatibility decision. Production
integrators should explicitly disable defaults, and dependency feature unification
must be inspected: another crate can enable `research` in the same Cargo graph.
The production Python dependency has `default-features = false` and does not
enable `cli`; installing the normal wheel no longer compiles legacy research.

## Python research migration

`stericx.assess_feature_domain` remains importable with its existing signature.
On production wheels it raises `NotImplementedError` with the exact research
build command; it never returns an empty or plausible diagnostic. Existing users
of this experimental function must build/install the research wheel above.
The research implementation and results remain unchanged. All other public
Python descriptor APIs retain their current behavior. Tests execute both builds:
production validates the explicit unavailable-feature error and research
validates the original independent NumPy domain calculation.

No aliases, descriptor defaults, scientific constants, historical fixtures or
coordinate/radius conventions are silently changed. The parser hardening changes
malformed extreme-count inputs from panics to explicit errors and does not alter
valid scientific outputs.

## Research and optional capabilities

The `research` feature groups reaction regression/selection, portable prediction
models, domain heuristics and their packed reaction storage. It also gates the
research CLI parse/buried-volume/fit/evaluate/predict/model/screen commands.
That `buried-volume` command is the legacy reaction-CSV-to-sigpack workflow;
the core buried-volume algorithms and `descriptors` command remain available.
The feature has one compatibility purpose; independent per-model flags would add
configuration complexity without a demonstrated benefit.

The density-grid API remains explicitly selected at runtime and has no additional
mandatory dependency to eliminate. The `profiling` Cargo feature remains optional.
NumPy/pandas and RDKit remain optional Python extras/imports. Eyring formulas are
small, independently tested, scientifically established helpers; isolating them
would complicate shared ensemble constants without a material dependency benefit.
This does not establish reaction simulation as the product's commercial purpose.

Approximate electronic-energy weighting remains an explicit mathematical option
with a distinct physical interpretation. The experiments claiming predictive
benefit remain research evidence, including failures. The engine does not silently
upgrade these weights to solution free energies or generate a quantum calculation.

`docs/`, `studies/`, root research Python dependencies, downloaded datasets and
external solver executables are not required for normal installed calculations.
Keep their historical paths and evidence seals. Production candidates must be
assembled from an explicit allowlist and inspected; the existing root crate
`include` rule currently includes tests, some of which reference external archive
files. Packaging review must address that before any distribution claim.

## Deliberate limits

No transition-state optimization, reaction search, microkinetics, general quantum
solver, hosted account, telemetry, automatic molecular-data upload or online
license enforcement is part of this campaign. Customer ML models and external
solvers remain surrounding applications. A numerical certificate bounds its
specified geometric integral; it does not certify the molecular structure,
radius model, catalyst species or chemical prediction.

The [feature audit](FEATURE_AUDIT.md) records purposes, validation, costs and
alternatives. Build/dependency/package measurements will be reported from the
fresh receipts; source isolation alone is not a claimed runtime speedup.
