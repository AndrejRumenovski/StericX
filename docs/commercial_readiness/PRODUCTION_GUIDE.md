# StericX production integration

StericX computes geometric molecular descriptors, summarizes supplied conformers,
and extracts supported results from external electronic-structure calculations.
Use it as a local Rust library, Python extension or command-line tool. It does
not generate scientifically valid structures automatically, solve electronic
structure, predict arbitrary reaction outcomes or establish regulatory fitness.

Read [PRODUCT_BOUNDARY.md](PRODUCT_BOUNDARY.md) for supported versus research
features, [SCIENTIFIC_SPECIFICATION.md](SCIENTIFIC_SPECIFICATION.md) for definitions
and [API_CONTRACT.md](API_CONTRACT.md) for units, defaults and error semantics.
The repository retains historical research and negative evidence. Those files
are not all cleared for redistribution. Existing project license terms remain
unchanged; consult [LICENSE_AUDIT.md](LICENSE_AUDIT.md).

## Installation

The Rust crate is 0.3.0; the Python package is 0.4.0rc1. Select the production
Rust boundary explicitly; legacy defaults retain research compatibility:

```sh
cargo +1.85.0 build --release --locked --offline --no-default-features --features cli
```

Offline source building requires an already populated dependency cache and Rust
toolchain. For a Python wheel, build in `python/` with Maturin and cached Cargo
dependencies, or install the prepared compatible local wheel without an index:

```sh
python3 -m venv evaluation_env
evaluation_env/bin/python -m pip install --no-index --no-deps /path/to/stericx.whl
```

Replace the placeholder with the complete local filename. The current local
wheel targets Linux x86-64/glibc 2.35 or newer and CPython 3.11–3.14. Consult
[PLATFORM_SUPPORT.md](PLATFORM_SUPPORT.md) for actual validation and limitations.
Geometry and saved electronic-output extraction require no NumPy, pandas, RDKit,
quantum solver, hosted account or network connection. Optional table/RDKit
adapters require separately installed dependencies. Do not install the research
root `pyproject.toml` merely to use the production wheel.

## Executed quickstart

The following examples are implementations in the evaluation directory, exercised
against the installed native wheel. They create original synthetic structures
locally; no downloaded molecular dataset is required:

```sh
evaluation_env/bin/python docs/commercial_readiness/evaluation/examples.py example_output
evaluation_env/bin/python docs/commercial_readiness/evaluation/synthetic_inputs.py inputs.jsonl --calculations 100
evaluation_env/bin/python docs/commercial_readiness/evaluation/evaluate.py inputs.jsonl evaluation_report --chunk-size 128 --threads 2
evaluation_env/bin/python docs/commercial_readiness/evaluation/validate_evaluation.py validation_output
```

Every output directory must be new. `examples.py` asserts results for one molecule,
file batches, explicit metal-centered geometry, supplied-weight ensembles,
electronic extraction and a named feature matrix. It produces files for the CLI:

```sh
target/release/stericx descriptors example_output/synthetic_a.xyz --donor-index 0 --reference-index 1 --format json
```

Use `stericx --help` and `stericx descriptors --help` for the actual CLI options.
The production CLI exposes descriptors and retained descriptive utility commands;
research model-fitting/prediction commands require an explicitly selected
research build. Not every advanced Rust/Python descriptor has a CLI flag.

Python's minimal direct calculation is:

```python
from stericx import DescriptorOptions, Molecule

molecule = Molecule.from_xyz_string("2\naxis\nC 0 0 0\nC 0 0 1.5\n")
result = molecule.descriptors(DescriptorOptions(donor_index=0, reference_index=1))
assert abs(result.sterimol.require().l - 3.2) < 1e-6
```

This two-sphere example checks bond-axis Sterimol; it is not a claim that every
other descriptor is defined for two atoms. Independent descriptor failures remain
visible. For a Rust consumer, select the local checkout or an appropriately
reviewed dependency source:

```toml
[dependencies]
steric_x = { path = "../StericX", default-features = false }
```

```rust
use steric_x::{geometry::parse_xyz, SterimolCalculator};

let molecule = parse_xyz("2\naxis\nC 0 0 0\nC 0 0 1.5\n")?;
let result = SterimolCalculator::compute(&molecule, 0, 1)?;
assert!((result.l - 3.2).abs() < 1e-6);
```

The statements belong inside a fallible function; the clean-reproduction
controller includes a complete executable consumer. Integrated requests use
`featurization::extract` or `extract_batch`; the evaluation generator provides
complete JSON examples for both free-ligand and explicit-metal definitions.

## Scientific inputs and results

Coordinates use Å, atom indices are zero-based in source order, volumes use Å³
and angles use degrees unless a specific field documents otherwise. Pin radius
tables/scales, center, hydrogen/metal selection, axis and frame. High-level
virtual-center defaults use 2.28 Å; low-level `BuriedVolumeConfig::default()`
retains 2.1 Å. These are different conventions, not interchangeable settings.

XYZ supplies coordinates but not authoritative bond topology. SDF/MOL topology
and explicit donor/neighbor declarations can resolve ambiguity. A metal complex
requires an explicit partition and donor mapping. Structure validity, oxidation
state and chemical plausibility are caller responsibilities beyond the engine's
numerical and structural checks. Consult the limited radius-table specification
before using unusual elements.

Finite-grid occupancy, continuous hard-sphere integration, certified bounds and
electron-density-grid quantities have distinct meanings. Certification bounds a
specified geometric integral. It does not certify the physical structure or
atomic radius model. Always inspect `target_met` and per-radius errors; a valid
enclosure can exhaust its budget without meeting the requested tolerance.

Supported electronic inputs are the validated xTB 6.4.0 artifact path and the
versioned canonical PySCF export described in the scientific specification. There
is no generic ORCA/Gaussian text parser. Orbital/charge/response quantities come
from the external calculation; StericX validates, converts and summarizes them.
Missing responses are not zero. Failed convergence, mismatched XYZ identity or
atom order, unsupported exports and incompatible ensemble methods must be handled
as explicit failures. Independent requests can use different methods, but their
columns are not automatically scientifically comparable.

## Batches, troubleshooting and privacy

`calculate_files` materializes ordered per-file outcomes. For large libraries,
use the bounded JSONL evaluation runner or explicit Rust/Python chunks. Repeated
labels are allowed; positional indices identify records. Inspect `report.json`:
`complete` means input exhaustion, and failed/unmet counts must be checked too.
Exit 3 denotes completed processing with failed or unmet records. Output rows
retain the original error and any justified partial result.

| Symptom | Action |
|---|---|
| Ambiguous donor/reference or degenerate frame | Check original atom order and supply scientifically justified explicit indices; do not invent a direction |
| Missing electronic property | Inspect external method/export/convergence and retain missingness; do not substitute zero |
| Unmet tolerance | Inspect bounds/budget; choose a justified budget or tolerance for the workflow and report the original failure |
| Unexpected difference from a reference | Match conventions first; consult [REFERENCE_DISCREPANCIES.md](REFERENCE_DISCREPANCIES.md) |
| High batch memory | Reduce chunk size, bound input records/budgets, and avoid nested unconstrained thread pools |
| Research API unavailable | Use the production alternative or deliberately build the optional research variant; research validity is not promoted by enabling it |
| Incompatible local wheel | Check interpreter/architecture/glibc; build and validate a compatible artifact rather than renaming a wheel |
| Interrupted processing | Inspect the valid output prefix and incomplete report; automatic resume and power-loss durability are not promised |

The core/evaluation workflow has no telemetry, automatic molecular upload or
account requirement. Local outputs can contain structures, properties and paths;
apply your own filesystem permissions, retention policy and resource limits.
Dependencies/tools may require downloads during preparation; optional research
controllers can access public sources. See [SECURITY_AUDIT.md](SECURITY_AUDIT.md).

Remove the dedicated virtual environment and chosen local output directories to
uninstall the evaluation; no service is installed. Preserve records required for
your own reproducibility. This campaign publishes nothing and makes no customer
data transfer part of evaluation.
