# StericX technical review file

**Internal Linux review only. NOT CLEARED FOR EXTERNAL DISTRIBUTION.** Use the artifact hashes, scientific input definitions and validation dates together. No regulatory qualification, independent certification or customer endorsement is represented.

## Architecture and verification

[Native library](../../src/lib.rs) → [geometry](../../src/geometry), [ensembles](../../src/ensemble), [electronic validation](../../src/electronic) → [integrated features](../../src/featurization.rs). The [CLI](../../src/main.rs) and [PyO3 bindings](../../python/rust/lib.rs) consume Rust implementations. The [Python facade](../../python/stericx/__init__.py) handles typed options, JSON and optional adapters. Rayon supplies bounded parallelism when configured. Native defaults for Rust consumers retain research compatibility, so deployment uses explicit feature selection. [Product boundary](../commercial_readiness/PRODUCT_BOUNDARY.md).

| Reviewer question | Evidence and reproducer |
|---|---|
| Which features and API shapes are covered? | [Scope](SUPPORTED_SCOPE.md), [API types, defaults and units](../commercial_readiness/API_CONTRACT.md), [mathematical definitions](../commercial_readiness/SCIENTIFIC_SPECIFICATION.md). CLI, integrated JSON and lower-level Rust methods expose different frame and correction choices. |
| Which numerical guarantees apply? | [Enclosure mathematics](../occupancy_precision/CONTINUOUS_MATHEMATICS.md), [regional derivation](../experimental_validation/REGIONAL_MATHEMATICS.md), [geometric extensions](../experimental_validation/NUMERICAL_FAILURE_ANALYSIS.md) and [failure budgets](results/limits.json). Finite-grid error and molecular-model uncertainty are outside those enclosures. |
| Which discrepancies survive? | [Assurance register](SCIENTIFIC_ASSURANCE.md) and [historical comparison results](results/comparisons.json). Keep the topology, B1, axis, radius, solver and precision limitations visible. |
| What can a reviewer independently run? | [Standalone protocol](INDEPENDENT_EVALUATION.md), [validation script](kit/validate.py), [analytic results](results/validation.json), [workflow test](kit/workflow_test.py). Larger internal panels under [exact replay](results/exact.json), [profiles](results/profiles.json), [regions](results/regions.json) and [electronic replay](results/portable.json) require workstation inputs. |
| Is the product useful on our data? | [Examples](INTEGRATION_GUIDE.md), [measurement protocol](BENCHMARK_PROTOCOL.md) and [support expectations](SUPPORT_POLICY.md). Compare actual workflow, conventions, resource envelope and adoption cost. [Value sensitivity](CUSTOMER_VALUE_MODEL.md) uses hypothetical inputs. |
| How reliable and fast is it? | [Current bounded stress](RELIABILITY_REPORT.md), [per-run records](results/stress.json), [matched preflight and denied timing window](results/comparisons.json), [previous measured performance](../commercial_readiness/INDUSTRIAL_BENCHMARKS.md). Distinguish repeated structures, kernels, end-to-end timing and current deployment. |
| How are installation and data handled? | [Setup](INSTALL.md), [tested platform](PLATFORM_QUALIFICATION.md), [offline test](offline_check.py), [per-command receipt](results/package.json), [data flow](DATA_PRIVACY.md). Customer controls the environment and data retention. |
| What must be reviewed for risk? | [Threat model](SECURITY_QUALIFICATION.md), [checks](results/checks.json), [SBOM](results/sbom.json), [manifest](results/manifest.json), [ownership](IP_REGISTER.md), [obligations](REDISTRIBUTION_MATRIX.md), [counsel brief](LEGAL_REVIEW_BRIEF.md). No exhaustive vulnerability or patent finding. |
| What constitutes acceptance? | [Protocol](PILOT_PROTOCOL.md) and [discovery materials](DISCOVERY_MATERIALS.md). Agree before measurement, retain dissent, require explicit sign-off. |

## Build, audit and replay instructions

[Build inputs and hashes](results/native.json) bind the native artifacts to db766a9f. No production Rust or binding sources changed from a4d8203e. The reader correction affects the Python evaluation adapter only. [Build helper](build_local.py) copies clean tracked sources to a temporary tree, remaps home paths, builds release CLI with cli only and the normal wheel, then checks for local home identifiers. The initial binaries contained workstation path strings including seven local path references in the wheel SBOM. Those files are excluded. The rebuilt wheel passed the full binding suite. Paths inside its generated CycloneDX metadata can refer to a temporary build root. They are not download instructions.

The [assembler](package_local.py) checks native hashes, exact wheel entries, notice bytes and original PH3 hashes. It uses an explicit file list and substitutes text for unavailable repository links. Root and binding notices include optional licenses for completeness. It exports 35 CLI and 33 binding graph identities including local packages and build dependencies, separate wheel CycloneDX output and Rust library copyright notices. Host shared objects remain customer-supplied. [Rust licensing context](https://www.rust-lang.org/policies/licenses). Never substitute a generic crate, source archive or Git checkout for the reviewed binary selection.

For local verification of the retained build, use the repository root and a new test name. No network or source rebuild is needed for this check if uv, strace and all four Python runtimes are already present.

~~~sh
(cd .stericx/pilot/candidate1 && sha256sum --check SHA256SUMS)
python3 docs/pilot_qualification/offline_check.py candidate1 separate_review
~~~

The [receipt](results/package.json) includes an outer SHA-256, separately hashed manifest, expected negative checks, log digests, network observations and interpreter versions. Use an independently trusted digest before opening an archive. Normal offline installations, clinical or production approval and permission to distribute are distinct decisions.

The internal build suite requires the [baseline](BASELINE.md) workstation caches, local immutable research inputs and disposable output paths. Do not overwrite existing evidence. For a fresh prepared workspace, execute requalify.py groups history, rust, science, wheels and security, then build_local.py, package_local.py with a fresh simple name and offline_check.py with that name and a fresh test name. Commands are relative to docs/pilot_qualification when naming scripts, executed from repository root. [Actual receipts](results/commands.json) contain commands, status, timings and log hashes. Some include workstation-specific tool locations. The old initial observer failure and the controlled timing refusal are expected historical records. Run the separate admission group only in a natural quiet window. New build timestamps and generated metadata can change archive bytes. Recompute and review the full manifest for every candidate.
