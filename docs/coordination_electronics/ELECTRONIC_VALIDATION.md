# Independent electronic and geometric validation

Correct extraction establishes agreement with the supplied calculation. It does
not establish that GFN2, PBE or TPSSh is physically accurate for every molecule,
spin state or experimental environment.

## Electronic checks

Six Rust electronic tests use real xTB water, PySCF water and unrestricted OH
outputs together with analytical variants. Independent Python/NumPy arithmetic
checks the actual outputs rather than calling the Rust helper as its reference.
Three Python integration tests also verify domain covariance/distance equations,
batch ordering, absent properties and method-incompatible ensembles.

| Requirement | Independent witness |
|---|---|
| Orbital parsing and energy units | Native xTB water HOMO −12.15012691 eV, LUMO +4.17645017 eV; total energy −5.06577460 Eh |
| Occupied/unoccupied and gap | Array masks over external occupations; gap 16.32657708 eV for the water fixture; energies deliberately reordered in an analytical test |
| Open shell | Actual unrestricted OH: 5 alpha and 4 beta electrons, distinct channel frontiers; analytical spatial SOMO and fractional-occupation cases |
| Charge mapping and sums | Independent native charge file versus JSON, all mapped atom charges and donor indices; missing natural scheme is not replaced with Mulliken |
| Dipole | SI conversion and Euclidean norm; printed xTB water 2.073 D agrees to printed precision; analytical (3,4,0) D gives 5 D |
| Polarizability | Diagonal tensor (1,2,3) Å³ gives isotropic 2 and anisotropy √3 Å³; real water finite-field tensor; nonsymmetric tensor rejected |
| ESP | Independent min/max/arithmetic mean of actual six-point values, with coordinates and sampling definition retained |
| Bond orders | Independent line parser for each reported WBO pair, converting 1-based indices to zero-based; duplicate/reversed pairs and invalid indices rejected |
| Energy conversion | Independent decimal witness 2 Eh = 54.422772491962 eV |
| Missing/malformed/failed results | Wrong schema, dimensions, nonfinite values, invalid occupations, inconsistent charge/spin/electron count, gap mismatch, absent provenance and failed process/SCF rejected |
| Geometry binding | Exact coordinate-byte SHA-256 and atom-order comparison; two CRLF source files expose and verify the newline-integrity check |

Across all **60 source-seeded Lu GFN2 results**, independent arithmetic and
separate charge/WBO files supplied **4,126 successful comparisons**. Full errors,
charge sums, orbital/bond counts and geometry hashes are in
`evidence_audit_v2/electronic.json`. The native xTB parser does not invent a
polarizability tensor from a scalar D4 model or invent descriptors from a missing
output file.

`validate_exports.py` independently validates the canonical PySCF exports through
the `electronic_reference` Rust executable. It checks each spin frontier,
unit-converted dipole vector/norm, polarizability trace/anisotropy, ESP summaries,
atomic mapping and unchanged provenance. The final seven-export audit accepts six exports and rejects the original
free-phosphine response. This includes four accepted new representative DFT
results plus the water and unrestricted OH fixtures; timed-out jobs provide no
invented export. The water and OH fixtures pass. The
first P(iPr)3 response calculation is deliberately rejected: the raw static
tensor has an off-diagonal asymmetry about 0.123 au despite converged field SCFs.
The tighter SCF/grid response calculation passes the unchanged tensor check,
with maximum asymmetry 0.0001091 au. Independent arithmetic also passes. The
first two independent checks of this tensor used a shortcut requiring exact
symmetry; their failures remain preserved. Evaluating the general Frobenius
invariant independently with NumPy resolves that reference-formula mismatch.
No Rust formula or acceptance tolerance changed and no tensor was symmetrized.

The schema's missing values are tested separately from zero. Ensemble complete-case
statistics remain missing if any state lacks that feature. Charge schemes,
method/basis/ECP/solvent/spin and atom correspondence must agree before ensemble
aggregation. Supplied populations and electronic-energy weighting retain the
existing thermodynamic validation; incompatible stoichiometries are rejected.

## New geometric reference checks

Five coordination tests cover explicit centers, complete ligand partition,
multidentate bite angles, donor geometry, selected/ancillary/all occupancy,
central-metal exclusion and incompatible metadata. Three integrated-feature and
three generic-domain tests exercise deterministic batches, coordinate binding,
same-species ensembles and training-only domains.

Independent Morfeus 0.8.0 and DBSTEP 2.2.0 calculations use the exact exported
Rust-represented atom coordinates/radii and declared center. No external default
radius table or invented virtual metal is substituted. Eighty cases cover
published and relaxed free/PdL/PdL2 structures and explicit all-ligand selections.

| Quantity | Morfeus mean / maximum absolute difference | DBSTEP mean / maximum absolute difference |
|---|---:|---:|
| Raw L, 60 selected-ligand cases, Å | 2.53e−7 / 4.74e−7 | 2.53e−7 / 4.74e−7 |
| B1, all 80 cases, Å | 0.00636 / 0.02540 | 0.00625 / 0.02368 |
| B5, all 80 cases, Å | 6.00e−5 / 2.16e−4 | 1.27e−7 / 2.38e−7 |
| Total %Vbur, all 80 cases, pp | 0.01641 / 0.04601 | Not claimed: no equivalent DBSTEP volume workflow run |

Sampled B1 angular grids and phases differ. Morfeus B5 involves its own rotation
handling. These comparisons retain the discrepancies and do not establish exact
mathematical equality of differently sampled definitions.

For all-ligand PdL2 occupancy, atoms lie behind the selected donor axis origin.
DBSTEP's implemented L=max(|z|+r) then differs from directional L=max(z+r), by up
to 0.63447 Å. Independent NumPy equations reproduce the DBSTEP value exactly and
Rust directional L within 4.75e−7 Å. This is a disclosed definition difference,
not evidence for changing the protected L kernel. Raw outputs and equation
witnesses are retained in [geometry_reference.json](results/geometry_reference.json)
and [L_definition_witnesses.json](results/L_definition_witnesses.json).

The Ni CIF extraction independently verifies formula, symmetry-expanded donor
distances and dppe graph isomorphism. Initial/final organic connectivity and
encoded stereochemistry are checked for every newly optimized Lu model. Forty
of 48 ETKDG-seeded PdL optimizations pass both the topology and additional-contact
admission rules. Rejected structures remain available for inspection.

Certified total/regional/radius tests use the existing validated integration
implementation. The new 200,000-cell validation of 44 requests reaches every
stated target with nested bounds and unchanged finite-grid predictive features.
This protects numerical definitions without converting geometric model error
into a claimed numerical certificate.

## Engineering replay

The full stable Rust suite and Rust 1.85 minimum-supported-toolchain suite each
pass **399 default-feature tests and 403 all-feature tests**, including
profiling/allocator checks. The rebuilt and locally wheel-installed Python
extension passes **74 tests**. Strict
Clippy and formatting checks pass. Apple AArch64 and Windows x86-64 all-target
compile checks pass with Rust 1.98.1; these are not runtime platform tests.
Native Miri and fresh ARM runtime execution were unavailable in the installed
toolchains and are not claimed.

The final-source historical replay preserves all 128,021 records in thirteen
lanes exactly, including serialized float bits and errors. Fresh
geometry/Kraken external reference runs preserve their existing unsupported
connectivity cases and definition-dependent residuals. Historical exact equality
and independent physical/reference agreement are distinct checks.

Both reference runners retain `scientific_pass=false`; their successful commands
do not certify every published definition. The inferred-connectivity lane has
eight topology disagreements and sixteen operation-level donor errors across
eight conformers. The explicit-topology lane has no operation errors and retains
the eight disagreements. Across 31,721 topology-mapped conformers, independent
same-center analytic L/B5 maximum errors are 1.314e−6/6.984e−7 Å. Matched-default
Morfeus volume on 573 selected cases has maximum difference 0.16874 pp. Complete
outlier dossiers remain in the diagnostic archive; no outliers are removed.

Valgrind memcheck reports zero errors for the new combined workload using the
corrected setup, with zero definitely/indirectly lost bytes. It also reports
304 possibly lost bytes in a thread/TLS allocation and 5,143,504 still-reachable
bytes; these remain in the raw report, so this is not a claim of zero retained
memory or a proof of every execution path. The first setup failed because LD_PRELOAD could not load its
interceptors through the workspace's space-containing path; that invalid run is
retained and is not reported as an engine memory error. The corrected local
no-space tool prefix resolves the setup issue without changing system tools.

The WBO allocation optimization reproduces all 80 integrated feature rows exactly
apart from explicitly excluded runtime fields. No existing numerical kernel or
scientific tolerance was changed to obtain an agreement result.
