# Supported scientific definitions

This specification describes the production modules classified in
[FEATURE_AUDIT.md](FEATURE_AUDIT.md). It freezes conventions, not a claim of
universal chemical accuracy. The source/constants/API hashes are in
[BASELINE.md](BASELINE.md); accepted changes and compatibility decisions are in
[PRODUCT_BOUNDARY.md](PRODUCT_BOUNDARY.md). Research regression/domain models
are outside the supported descriptor specification.

## Shared inputs, representation and selection

Coordinates and lengths are in Å unless a format explicitly states otherwise.
`Atom.position` and `vdw_radius` are binary32; parsing more decimal digits does
not create more stored precision. Standalone `AtomicSphere` centers/radii are
binary64. Indices are zero-based in Rust/Python; native xTB WBO text is one-based
and converted on import. Source atom order, explicit bonds and identity mappings
must remain associated. A rigid transformation that rounds coordinates changes
the represented input; exact real invariance does not imply bitwise invariance
after that rounding.

XYZ supplies coordinates but no bonds, stereochemistry, charge or spin.
SDF V2000 supplies explicit atom/bond topology; unsupported formats must be
converted by the caller with preserved mapping. Inferred bonds use distance
≤1.3 times the sum of the following covalent radii. This heuristic can include
close nonbonded contacts. Explicit topology is preferred. Trivalent donor
helpers require three distinct bonded neighbors, including H. Multiple possible
donors, tied automatic heavy-atom axes and ambiguous planar centers require
explicit selections. No graph is chemically validated merely by parsing it.

| Element | Stored van der Waals radius, Å | Covalent radius, Å |
|---|---:|---:|
| H | 1.20 | 0.31 |
| B | 1.92 | 0.84 |
| C | 1.70 | 0.76 |
| N | 1.55 | 0.71 |
| O | 1.52 | 0.66 |
| F | 1.47 | 0.57 |
| Si | 2.10 | 1.11 |
| P | 1.80 | 1.07 |
| S | 1.80 | 1.05 |
| Cl | 1.75 | 1.02 |
| Br | 1.85 | 1.20 |
| I | 1.98 | 1.39 |
| Every other label | **1.80 fallback, unvalidated** | **0.77 fallback, unvalidated** |

These are the actual binary32 constants in `src/geometry/xyz.rs`, a limited
Bondi-style/Cordero table, not a complete periodic-table parameterization.
Element labels outside the table are not rejected by coordinate ingestion.
Production use of their occupancy requires independently justified explicit
radii and topology. A metal used only as a reference center does not need to
contribute a hard sphere. The explicit complex API excludes its central metal
from occupancy; generic raw geometry APIs do not automatically remove metals.
Hydrogens defining a frame are independent of the occupancy H policy.

References: [Bondi, van der Waals volumes and radii (1964)](https://doi.org/10.1021/j100785a001),
[Cordero et al., covalent radii (2008)](https://doi.org/10.1039/B801115J).
The enumerated implementation table governs reproduction; citing these papers
does not validate the fallback values or establish rights to source datasets.

## Sterimol L, B1 and B5

Let the origin be o, the unit forward axis u, retained atomic centers pᵢ,
atomic radii rᵢ, axial projection zᵢ=(pᵢ−o)·u, and transverse vector
tᵢ=(pᵢ−o)−zᵢu. The implemented definitions are

- raw L = maxᵢ(zᵢ+rᵢ);
- B5 = maxᵢ(‖tᵢ‖+rᵢ);
- h(v) = max(0, maxᵢ(tᵢ·v+rᵢ)), for transverse unit v;
- continuous B1 = minᵥ h(v); sampled B1 is the minimum over the chosen grid.

All three outputs have units Å. B1 is signed transverse support clipped at
zero, not a minimum atom-axis distance. L is directional, not max(|zᵢ|+rᵢ).
`compute(attachment,neighbor)` points from attachment to neighbor and excludes
the attachment atom. `compute_with_dummy(base,dummy)` points from dummy to base
and includes all real atoms. Generic APIs use each supplied radius directly;
they do not implicitly apply the volume scale or exclude H.

The compatibility method uses 360 one-degree directions in its shortest-arc
transverse frame. Explicit `n_rot_vectors≥2` uses endpoint-inclusive directions
from 0 to 2π. L/B5 use wider projections and return f32; the historical B1 scan
retains f32 support arithmetic. The separate continuous method uses f64 and
enumerates stationary supports and pairwise support-equality directions,
O(n³) in its straightforward implementation. Its candidate set is exact in real
arithmetic, but it is **not** a certified floating-point error interval.

For an N-point endpoint-inclusive scan, the angular discretization excess in B1
is at most ρπ/(N−1), where ρ=max‖tᵢ‖, apart from arithmetic. Finite sampling can
change with frame phase under rotation. Continuous B1 removes that discretization,
not source-coordinate uncertainty. Defaults remain unchanged.

Coordination-oriented high-level descriptors add the historical **+0.40 Å** to
raw L; raw Rust geometric and continuous methods do not. Record the axis,
attachment selection, correction, radii and scan count when comparing tools.
Invalid indices, nonfinite/negative radii, coincident axes, empty retained
envelopes or unrepresentable ordinary f32 outputs fail explicitly. Zero atom
radii are permitted here. Extremely large sampling counts remain caller-controlled
work; this is not an untrusted-service resource quota.

Foundations: Verloop, Hoogenstraaten and Tipker, *Development and Application of
New Steric Substituent Parameters in Drug Design* (1976); Verloop's
[later Sterimol development](https://www.sciencedirect.com/science/article/pii/B9780080292229500512).
See [independent continuous validation](../ultimate_engine/NUMERICAL_ACCURACY.md)
and [convention discrepancies](REFERENCE_DISCREPANCIES.md).

## Occupied volume and percent buried volume

With integration sphere S=B(c,R) and selected atomic balls Aᵢ=B(pᵢ,rᵢ), the
continuous geometric target is V=∫1S(x)·1∪Aᵢ(x) dx. Percent buried volume is
100V/(4πR³/3). Overlapping balls form a union, not a sum. Boundary contacts
have zero continuous volume. This hard-sphere model does not represent an
electron density, solvent-accessible surface, molecular free energy or measured
reaction rate. A certificate for V does not establish the correctness of c,
coordinates, atom selection or the radius model.

Default volume settings are R=3.5 Å, radii scale=1.17 and H excluded.
`BuriedVolumeConfig::default()` uses virtual center distance **2.1 Å**;
the modern descriptor CLI/Python defaults use **2.28 Å** for the established
Kraken-matched convention. The legacy research `buried-volume` command retains
its 2.1-Å convention. Set this explicitly across interfaces. Center distance is
irrelevant to an explicitly supplied metal center but remains a validated
positive configuration field for compatibility.

### Native finite grid

`density` is requested volume per grid point in Å³, **not a linear step**.
The rounded lattice side count derives from
round(cuberoot((4πR³/3)/density·6/π)), with minimum side 2. The authoritative
f32 lattice construction, sphere filtering, point ordering and inclusive atomic
predicate `(dx*dx+dy*dy)+dz*dz <= radius²` are retained. SIMD preserves that
operation grouping and exact union masks. Nearby radii/densities are separate
cache keys. Reassociating the predicate or enabling fast-math can change outputs.

For each region, occupied fraction equals occupied-node count divided by that
region's own node count; multiplying by its analytic region volume gives Å³.
The standard trivalent summary averages total/hemisphere estimates over three
donor-plane frames and reports regional minima/maxima across these frames.
No sampling-error certificate is returned. Finer density need not improve every
input monotonically. Positive finite R, density, scale and center distance are
required; unrepresentable grids and empty sampling regions fail. The allocation
range guard is not a practical memory quota: callers must budget fine grids.

### Continuous methods and bounds

| Explicit method | Algorithm | Numerical statement |
|---|---|---|
| `MidpointSlices` | Merge clipped Z chords on an XY midpoint grid, compensated sum | Estimate only; no bound or target-met claim; subdivisions 1…8192 |
| `Reference` | Outward-rounded analytical cases, otherwise adaptive 3D boxes | Continuous lower/upper bounds and `target_met`; positive finite tolerance and positive box budget |
| `sphere_union_volume_certified` | Analytical cases or adaptive XY chord ranges; proved smooth patches use derivative remainder | Bounds include integration and arithmetic under the stated contract; positive finite tolerance and positive cell budget |
| `…_certified_geometric` | Additional exact separation/triangle-free overlap proofs and subnormal volume bound; otherwise original certified fallback | Same enclosure target; separate opt-in method, not a general pairwise-overlap approximation |
| Certified regions/profile | Shared regional chord tree, independent integration for each distinct radius | Per-region bounds, status and per-radius errors; no interpolation certificate |

Standalone binary64 balls require finite |coordinate|≤1e100 Å and
0≤atomic radius≤1e100 Å; integration radius must be >0. A zero-radius ball
has zero measure. Molecular wrappers require retained positive atom radii and
positive scale. Bounds refer to the **rounded f64 scaled radii** and represented
local coordinates. IEEE round-to-nearest, gradual underflow and no unsafe
fast-math/FMA rewrite are required. Adjacent-float widening encloses elementary
operations; exact-contact and subnormal specializations preserve those assumptions.

For a proven smooth cell with area A and widths wₓ,wᵧ, the midpoint remainder
is bounded by A(wₓ² sup|fₓₓ|+wᵧ² sup|fᵧᵧ|)/24. If topology/derivative bounds
cannot be proved, conservative chord ranges remain. Reference boxes classify
inside/outside/uncertain cells. Full derivations and rounding details are in
[CONTINUOUS_MATHEMATICS.md](../occupancy_precision/CONTINUOUS_MATHEMATICS.md)
and [geometric/subnormal proofs](../experimental_validation/NUMERICAL_FAILURE_ANALYSIS.md).
[NIST quadrature theory](https://dlmf.nist.gov/3.5) supplies background; it is
not an independent certification of this implementation.

The estimate lies within [lower,upper]; its absolute bound encloses its maximum
distance to either endpoint. Relative bound divides by a positive certified
lower volume and is otherwise absent (also absent if unrepresentable). A target
is met only when the bound satisfies the requested tolerance. Budget exhaustion
and floating-point limits return the best enclosure and false status, not a
silently uncertified estimate. Contradictory enclosures fail. Runtime fields are
diagnostic and excluded from deterministic scientific comparisons. Default
certified total options are 0.05 Å³ and 262,143 XY cells; these are not promises
that every geometry meets that tolerance.

Reference: [Clavier and Nolan, percent buried volume (2010)](https://doi.org/10.1039/B922984A).

## Frames, regions, profiles and transformations

Virtual center c opposes the sum of the three normalized donor-to-neighbor
vectors, at the declared center distance. It is a geometric convention, not a
computed electronic lone pair. Planar sign ambiguity requires an explicit
center; degenerate donor/plane axes fail. Each source-identified plane produces
an orthonormal frame. Negative local Z faces the donor from c; a chosen
substituent fixes the transverse plane. `axes` stores local unit axes expressed
in the source frame. Transformation is local coordinates `(p−c)·axis`.

Quadrants in local XY are (++), (−+), (−−), (+−). Octants are these four at
z≥0 followed by the four at z<0. Zero belongs to the positive region. Near is
negative Z, far positive Z. In continuous integrals the separating planes have
zero measure. Total = sum of continuous octants; a quadrant combines its two
Z halves. Percentages divide by the region's own sphere fraction (quarter or
eighth), not total sphere volume. Finite grids use separate region populations:
their normalized volume sums **need not equal total** on odd grids.

Certified prepared molecular frames retain the established f32 subtraction/dot
convention, then expose local f64 spheres. Their certificate does not bound the
rounding error of an ideal real-valued rotation. Explicit complex occupancy
can be selected independently of the atoms defining the frame.

Radius profiles hold center, selection, radii scale and prepared frame fixed.
They preserve requested order, duplicate radii and individual errors. Certified
exact duplicate radii reuse the corresponding result; other radii get their
own integration. Occupied continuous volume is nondecreasing in R for this fixed
geometry. Percent buried volume need not increase. Discrete-grid estimates do
not acquire monotonicity merely because the continuous target has it.

## Explicit metal coordination

`MetalComplex` validates a caller-supplied metal index, atom partition, ligand
instances/roles, donors, charge, multiplicity, mapping and structure origin.
It does not infer the catalytically active species or optimize a geometry.
The central metal defines c and is excluded from selected occupancy. Selection
may include named ligands, all investigated/ancillary ligands, all declared
nonmetal atoms, or explicit include/exclude sets. Duplicate/invalid selections
fail; exclude entries must belong to the inclusion. No omitted ligand is
silently filled in.

Donor distances are ‖pdonor−c‖ in Å. Pair angles are
acos(clamp(uᵢ·uⱼ,−1,1)) in degrees; pairs within one ligand instance are labeled
bite angles. Coordination number counts declared donors. CN=2 reports departure
from 180°. CN=4 reports RMS of the six sorted angles against
[90,90,90,90,180,180] and against six arccos(−1/3) tetrahedral angles. These
geometric summaries are not unique coordination-geometry or oxidation-state
classifiers. Coordination distances are not bond orders.

## Pyramidalization

For distinct normalized donor-neighbor vectors a,b,c, P=|a·(b×c)|. For each
apex, orient the other two vectors' plane normal toward it; α is acos of the
apex/normal dot product, signed negative when the apex projects positively on
the other two vectors' bisector. `pyr_alpha` is the mean of the three signed
angles, in degrees. If that mean is negative, return P←2−P. P is dimensionless.
An orthogonal triad gives P=1; an ideal tetrahedral triad gives 4/(3√3);
a planar triad gives P=0. Coincident or collinear defining directions fail.
Canonical vector ordering stabilizes neighbor permutation reductions.

This follows [Radhakrishnan and Agranat, Measures of pyramidalization (1991)](https://doi.org/10.1007/BF00676621) with the documented inversion
extension; `pyr_alpha` is not Morfeus's distinct Gavrish `P_angle`.
[Definitions and primary-reference links](https://digital-chemistry-laboratory.github.io/morfeus/pyramidalization.html).
It measures supplied local geometry, not inversion kinetics or experimental
selectivity. A failed predictive experiment does not invalidate its definition.

## Conformer statistics and populations

Statistics describe the **supplied finite conformer list**. For n admitted values,
mean=Σxᵢ/n, population variance=Σ(xᵢ−mean)²/n (not n−1), standard deviation is
its square root, and median averages the two central order statistics. Extrema
retain all exactly tied source conformer identities. Units follow the descriptor;
variance is not directly exported as a new feature. Missing inputs/results and
coverage are retained. Complete-ensemble statistics are unavailable when a
required conformer fails unless an explicit available-case policy is selected.
Available-case weights renormalize over admitted mass and report that mass.

Supplied finite nonnegative weights with positive sum are normalized and labeled
as supplied. Energy-derived populations use
wᵢ ∝ gᵢ exp(−(Eᵢ−Emin)/(RT)), normalized after log stabilization. Positive
temperature, positive declared degeneracy, complete energies, shared units,
energy kind and method/model, plus explicit assumptions are required. Gibbs
free energies must be evaluated at the population temperature. Electronic and
force-field energies yield approximate weights, not proven equilibrium
populations. No missing energy is replaced by zero or uniform population.

Units supported are kcal/mol, kJ/mol, Eh and eV. The exact thermochemical kcal
is 4184 J. Constants retained in source are R=0.0019872042586408316
kcal mol⁻¹ K⁻¹, Nₐ=6.02214076e23 mol⁻¹, e=1.602176634e−19 C and
Eh=4.359744722206e−18 J. The implementation subtracts energies in their original
unit before conversion to preserve small differences. Ensemble completeness,
solvation, symmetry/degeneracy and conformer interconversion remain physical
assumptions, not numerical guarantees.

## Electronic extraction and integrated features

StericX reads external calculations; it does not solve electronic structure.
Native support is verified GFN2-xTB 6.4.0 JSON plus successful process/convergence
logs and optional WBO. A separate schema-version-1 PySCF export carries explicit
provenance; arbitrary PySCF console, ORCA and Gaussian outputs are unsupported.
Nonconverged calculations cannot produce successful feature rows. The native
version check currently accepts the `6.4.0` prefix and exact agreement with
caller metadata; suffixes are not evidence that every downstream fork was tested.

| Quantity | Definition, units and origin |
|---|---|
| Total energy | External electronic energy, converted to eV where requested; not solution free energy |
| Frontier orbital energies | HOMO=max occupied ε, LUMO=min empty ε; eV per spin channel; occupancy tolerance 1e−6 |
| Gap | LUMO−HOMO within that channel; not optical excitation or ΔSCF affinity/ionization |
| Atomic/donor/metal charges | External named population-analysis values in e, mapped to atom identity; schemes are distinct |
| Bond orders | Named external Wiberg/Mayer values, dimensionless; missing printed pairs remain missing |
| Dipole | External Cartesian vector/origin; magnitude in Debye; charged-system origin dependence retained |
| Polarizability | External static tensor; isotropic Tr(α)/3 and anisotropy sqrt(3/2)‖α−Tr(α)I/3‖F in Å³ |
| ESP samples | External potential for +1e at specified points in Eh/e; min/max/mean only over those points |

Spatial occupations may be 0/1/2, alpha/beta 0/1. Fractional occupations leave
frontiers unavailable with a reason; absent occupied/empty orbitals also remain
missing. Native open-shell xTB's single spatial array is `spin_unresolved`, not
fabricated alpha/beta spectra. Non-Aufbau negative gaps warn. Orbitals/response
describe the whole calculated complex even when only one ligand supplies steric
occupancy. No orbital-fragment decomposition is inferred.

Validation checks schema, finite quantities, atom labels/numbers, dimensional
consistency, total charge, occupation sums, represented electrons including ECP
metadata, multiplicity/spin, named schemes, duplicate bond pairs, reported gap
and tensor symmetry. Conversion constants are Eh=27.211386245981 eV,
a₀=0.529177210544 Å, atomic dipole=2.541746471473254 D, atomic polarizability
volume=a₀³ Å³. [CODATA source](https://physics.nist.gov/cuu/Constants/Table/allascii.txt).

`FeatureRequest` binds electronics to exact XYZ bytes using SHA-256, atom order,
identity and complex charge/multiplicity. Different newline encodings have
different hashes. Features retain value, units, source and optional numerical
bound. A batch can contain different calculation methods, but provenance must
be checked before combining columns; the extractor does not certify an arbitrary
downstream table as method-compatible. Cross-conformer electronic aggregation
requires compatible methods. Unknown/missing properties stay null/errors.

Full format, response-generation and method-dependent limitations are in
[ELECTRONIC_METHODOLOGY.md](../coordination_electronics/ELECTRONIC_METHODOLOGY.md).
Six fixed Cartesian ESP points are orientation dependent and do not define a
surface ESP. A parser's agreement with external values does not establish
the external Hamiltonian's physical accuracy.

## Optional scalar electron-density volume

The caller declares total electron density in electrons/Bohr³ with provenance.
Positive-count scalar Gaussian cubes use Bohr coordinates and explicit vectors;
negative-count unit extensions and orbital cubes are rejected. Parsing permits
finite nondegenerate grid metadata; the occupancy calculation supports only
positive isotropic, axis-aligned grids and a sphere contained within the grid.
Node occupancy is strictly density>threshold. Each admitted node contributes
its declared cell volume; sphere clipping is a discrete node predicate. No
interpolation, zero padding or hard-sphere substitution is performed. Threshold
must be explicit, finite and positive in electrons/Bohr³; finite output does not certify a continuous
isosurface volume. Grid resolution, threshold, method and units determine the
result. See [density validation](../ultimate_engine/SCIENTIFIC_AUDIT.md).

## Specialized Eyring helpers

For an absolute activation free energy ΔG‡ in kcal/mol and T>0 K,
k=(kBT/h)exp(−ΔG‡/RT), with unit transmission coefficient and s⁻¹ convention.
kB=1.380649e−23 J/K and h=6.62607015e−34 J·s. Checked APIs distinguish invalid
input, f32 underflow and overflow; log-rate API retains extreme valid values.
Legacy unchecked calls may return NaN/zero/infinity and are not the preferred
production validation surface. A barrier **difference** cannot determine an
absolute rate. `ddg=G‡S−G‡R` gives R preference when positive; major/minor fractions
use a stable logistic and ee magnitude=100 tanh(|ddg|/(2RT)). Product labels
preserve the sign separately. These equations assume the declared kinetic model;
no pathway search, competing-mechanism resolution or microkinetic solver exists.

## Assurance boundary

[NUMERICAL_ASSURANCE.md](NUMERICAL_ASSURANCE.md) distinguishes exact replay,
independent references, mathematical identities and empirical tests. Unknown
radius fallbacks, ambiguous chemical states, incomplete ensembles, unverified
solver versions and exhausted numerical budgets restrict the supported scope.
None is repaired by claiming universal agreement with another package.
