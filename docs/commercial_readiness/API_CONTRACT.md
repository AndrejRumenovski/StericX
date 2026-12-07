# Production API contract

Source scope: native crate 0.3.0 and Python 0.4.0rc1, commercial-readiness branch.
The complete frozen declaration inventory is in [FEATURE_AUDIT.md](FEATURE_AUDIT.md).
Scientific definitions, defaults and precision limits are authoritative in
[SCIENTIFIC_SPECIFICATION.md](SCIENTIFIC_SPECIFICATION.md); this document describes
how callers receive them. Neither a development version nor a historical test
count is a universal stability or platform guarantee.

## Installation boundary and compatibility

Rust production library: `steric_x` with `default-features = false`. Production
CLI: `--no-default-features --features cli`. Legacy defaults retain `cli,research`
for existing Rust callers. The ordinary Python wheel selects the production
library; a separately built `--features research` wheel enables the old domain
diagnostic. `assess_feature_domain` remains importable and raises
`NotImplementedError` in the normal wheel. No other public name was intentionally
removed. See [PRODUCT_BOUNDARY.md](PRODUCT_BOUNDARY.md) for migration.

Python is a thin PyO3/JSON transport layer. Descriptor equations, conformer
statistics and populations are implemented in Rust. Python requires 3.11–3.14
in package metadata, with actual runtime evidence distinguished from declared
compatibility in the platform report. NumPy, Pandas and RDKit are optional.
There is no mandatory Rust compiler after installing a compatible native wheel.

## Inputs, units and conventions

- Coordinates/radii are Å; hard-sphere occupied volume is Å³ and percent buried
  volume is percent, not a fraction. Atom indices are zero-based source order.
  Source f32 coordinates/radii and native f32 descriptors are not arbitrary
  precision; certified represented-ball APIs and aggregate statistics use f64.
- XYZ/SDF/MOL readers support the documented textual formats; XYZ does not carry
  an explicit bond graph. SDF topology is retained. RDKit import uses existing
  conformers and atom order, preserving bonds without optimizing or generating
  coordinates. Unsupported formats and invalid topology must not be guessed.
- `Molecule` requires exactly one source conformer; use `Ensemble` for multiple
  records. Source order, positional indices, duplicate/blank labels and failures
  are preserved. Labels are not unique record keys.
- High-level `DescriptorOptions` defaults: donor P, bond Sterimol axis, R=3.5,
  density=0.01 Å³/point, virtual-center distance=2.28 Å, radius scale=1.17,
  hydrogens excluded from buried volume. Low-level `BuriedVolumeConfig::default`
  retains **2.1 Å**. Pin parameters when comparing entry points or competitors.
- An explicit source-coordinate center overrides virtual-center inference.
  Ambiguous donor/axis choices can fail; explicit donor/reference/neighbors and
  frame declarations are preferable for reproducible industrial integration.
  The radius table is limited and falls back for other elements; a recognized
  element symbol does not establish a validated radius model for that element.
- Finite-grid, noncertified continuous, certified continuous and density-based
  volumes are distinct methods. Do not substitute a finite-grid tolerance for a
  certified absolute-volume tolerance, or infer physical accuracy from bounds.

## Rust surfaces

| Surface | Inputs / results / caller obligations |
|---|---|
| `geometry` parsing and calculators | Parsed molecule/topology plus explicit settings; fallible high-level methods return `Result`. Preserve `GeometryError`, `BuriedVolumeError` or `DescriptorError` context. Some low-level helpers accept already checked indices/frames; they are not an untrusted-input facade. |
| Continuous/certified sphere-union APIs | `AtomicSphere` region and atom balls; explicit algorithm/options. Certified results carry bounds, status and `target_met`; check the flag even when `Result` is `Ok`. |
| `coordination::MetalComplex` | Explicit metal, charge, multiplicity, ligand partition and donor mapping. Construction validates the declaration; it does not establish oxidation state, stable coordination chemistry or an active catalyst. Selection/frame methods retain original atom indices and exclude the central metal. |
| `ensemble` | Ordered source records, optional typed energies, options and missing-data policy. Per-descriptor outcomes survive independent failures. Statistics retain complete/missing counts and selected population assumptions. |
| `profiles` | Ordered radii at a fixed center; duplicate requests retained. Requested and evaluated radii are distinct where f32 conversion occurs. Per-radius failure is visible. |
| `density` | Declared total-electron-density Cube field, units, threshold and center; separate node quadrature, not certified hard-sphere volume. |
| `electronic` | xTB 6.4.0 artifacts or supported canonical PySCF export; source identities, convergence, method and atom mappings validated. No quantum solver is invoked. Unsupported/missing properties remain errors or explicit absence. |
| `featurization::extract` / `extract_batch` | Explicit typed `FeatureRequest`; ordered `Result<FeatureRow, String>` per request. `extract_batch` uses the current Rayon pool. Caller can install a bounded pool and chunk a library. |
| `featurization::aggregate_features` | Compatible feature rows, explicit structural correspondence and weighting. Complete-case statistics and method/species checks; incompatible methods are rejected for this aggregation. |
| `kinetics` | Restricted algebraic Eyring/product-ratio helper, not reaction-pathway prediction. Low-level legacy functions retain mathematical input preconditions. |

The engine does not promise every error type has a machine-readable enum code.
Several established APIs return `String` or a message-bearing descriptor error.
Do not parse exact message wording as a stable taxonomy. A future typed-error
extension would need compatibility review; this campaign does not silently change
existing result shapes just to claim a uniformly structured API.

## Python surfaces and result schemas

`Molecule.from_file/from_xyz_string/from_sdf_string/from_rdkit` produces one
molecule. `Molecule.descriptors(options)` returns a `ConformerResult` with separate
`geometry`, `sterimol`, `buried_volume` and `pyramidalization` outcomes. Inspect
`.successful`, `.error` and `.value`, or call `.require()` to raise on failure.
Pyramidalization being unavailable does not invalidate a successful Sterimol result.

`Ensemble.from_file/from_sdf/from_sdf_string/from_xyz_string/from_rdkit` preserves
ordered records. `set_energies` requires one entry per source record and validates
the complete assignment before changing state. `descriptors` accepts explicit
`Boltzmann`, `SuppliedWeights` or no population and a missing-data policy. Defaults
require complete results for the relevant summary; missing population is not an
implicit equal thermodynamic population. Summary counts/errors and original
per-conformer outcomes remain accessible.

`EnsembleResult.to_dict()` returns a copy of the full native payload.
`to_records()` retains source keys, missing values and error columns.
`to_pandas()` adds unit/options/missing-policy metadata to a DataFrame.
`to_numpy()` returns a structured copied array: failed numeric values become NaN
with explicit error columns. These output adapters do not provide zero-copy
coordinate input or a dedicated contiguous-array batch API. No such capability
is advertised. Input/output conversions and allocations are measured separately.

`calculate_files(paths, options, threads=...)` returns one ordered `BatchItem`
per supplied path, including unreadable files and failed conformers. It
materializes the batch. `threads=0` raises `InputError`; a positive value creates
an explicit Rayon pool for that call, while `None` uses the existing global pool.
Avoid nested unconstrained Python/Rayon pools. Read/compute paths release the GIL;
Python JSON/dataclass work still runs in Python. Concurrent mutation of the same
ensemble is not a promised application workflow.

`molecular_features(requests, threads=...)` accepts the Rust `FeatureRequest`
schema, with required fields:

```text
identity, xyz, geometry_provenance, definition, config,
certified, profile_radii, electronic
```

`definition.kind` is `free_ligand` (explicit donor, three neighbors, plane atom)
or `metal_complex` (complete complex definition, atom selection and frame).
`certified: null` omits certification and requires an empty profile-radii list.
`electronic: null` omits electronic extraction. Other electronic variants are
`validated_export` and `xtb640`; neither permits treating a failed external
calculation as successful. Preserve exact XYZ bytes when binding electronic
geometry hashes: changing whitespace changes the identity digest.

Each successfully deserialized request receives exactly one `{"Ok": row}` or
`{"Err": message}`. `FeatureRow.schema_version` is 1; rows contain settings,
selected atom indices, axes, geometry SHA-256, provenance, warnings, certificates
and a named feature map. Every feature records `unit`, `value`, numerical error
bound when available, and source. Missing properties use `null`, never a fabricated
zero. Missing electronic calculation leaves a warning and no imputed panel.
Do not assume two rows in a batch use compatible electronic methods: independent
batch extraction deliberately permits heterogeneous provenance. Check it before
training or joining a feature table. Ensemble aggregation applies stricter checks.

**Schema failures are batch-level:** malformed request dictionaries, invalid
JSON values or unknown fields can fail deserialization before per-record Rust
work starts. A caller accepting heterogeneous untrusted JSON records must isolate
schema failures (for example, retry that chunk record by record), preserve all
input positions and report every rejected row. This limitation is distinct from
the ordered per-record calculation errors of a valid request batch.

`molecular_feature_ensemble` uses explicit correspondence and weighting, raises
on a failed required row, and does not silently combine incompatible methods.
Its optional electronic-energy weighting remains an assumption-dependent
approximation, not a physical solution-free-energy population.

## Error and numerical status handling

| Condition | Contract |
|---|---|
| Invalid JSON/shape, unsupported file, bad options | Python `InputError` or source-record failure; Rust parsing/descriptor result error. Invalid Python argument types can also raise Python `TypeError`/conversion errors. |
| Unavailable scientific descriptor | Per-descriptor error or `Feature.value = null`, with context. Inspect the relevant outcome; never use success of another field to fill this one. |
| Invalid population / incompatible energies | `PopulationError`, native population error, or an explicit statistics error; no silent reweighting as thermodynamics. |
| External electronic failure / incompatible provenance | Extraction error; no successful electronic feature row from an explicitly failed calculation. Missing quantities in otherwise valid output remain absent. |
| Unmet certified target | Valid best bounds plus `target_met = false` and status. This may be an `Ok` result; callers must explicitly enforce their tolerance policy. |
| Geometric/numerical invalidity | Fallible descriptor error; high-level paths reject nonfinite/degenerate/unrepresentable input. |
| Density declaration/data error | `DensityError` with context, distinct from the hard-sphere method. |
| Experimental capability unavailable | Normal Python wheel's retained research wrapper raises `NotImplementedError`. |
| Internal panic, resource exhaustion, interrupted I/O | Not a normal scientific result and not guaranteed recoverable. Preserve partial outputs and diagnose; do not replace with plausible values or classify as convergence. |

Python's four exported calculation/input/population/density exception classes
inherit `ValueError`. `.require()` converts a recorded failure to
`CalculationError`; retained `Failure.code` is a coarse family code, not an
exhaustive stable enum. Certified status is stronger than an error-string heuristic.

## CLI and deterministic integration

The production CLI retains `descriptors`, `db`, `search`, `simulate` and help.
Reaction training/evaluation/packed-model operations require the research feature.
Use `stericx <command> --help` from the actual built artifact; command-specific
schemas are not interchangeable with the integrated `FeatureRow` API. The CLI
does not expose every certified/electronic API; use Rust or Python where needed.

Descriptor CLI parallel work preserves input order. Recoverable per-file errors
are reported rather than silently omitted; check stdout **and stderr**, because
the legacy descriptor command's per-file error reporting is not a unified
versioned JSON error envelope. Top-level command errors exit 2. Clap usage/help
has its own standard exit behavior. Database/search discovery now rejects cycles
instead of silently repeating paths. Local output replacement is per-file atomic
where implemented, not a multi-file transaction or resumable database.

For identical source, build, settings and inputs, ordered outputs are protected by
the historical exact replay and thread-order tests. Floating-point results across
arbitrary platforms/toolchains are not promised bit-identical. Hash source input
bytes, retain full settings/provenance and record versions. Do not depend on JSON
object key order; record order and field meaning are the relevant contracts.

Remaining integration limits are explicit: copied JSON transport, no global
streaming guarantee for a whole library, coarse legacy error taxonomy, no stable
cross-language C ABI/embedded SDK ABI, no blanket cross-platform bit identity and
no silent policy for scientifically incomparable electronic methods.
