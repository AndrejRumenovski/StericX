# Electronic and integrated descriptor methodology

Rust extracts and validates quantities from external calculations; it does not
solve the electronic Schrödinger or Kohn–Sham equations. The supported native
output contract is xTB **6.4.0** JSON plus successful process/convergence logs and
optional WBO text. PySCF calculations use an explicit, versioned canonical export
from `pyscf_export.py`; arbitrary PySCF console text is not claimed to be supported.
Other versions/programs need a verified adapter, not optimistic format guessing.

## Definitions and units

Let εi and ni be orbital energies and occupations in a specified spin channel.
For integer occupations, HOMO = max{εi: ni>0}, LUMO = min{εi: ni=0}, and the
orbital gap is LUMO−HOMO. Classification uses a 1e−6 numerical occupation
tolerance. Spatial orbitals permit occupation 0/1/2; unrestricted alpha and beta
orbitals permit 0/1 independently. Alpha and beta frontiers are separate columns.
A singly occupied spatial frontier is identified explicitly. Fractional
occupations produce unavailable frontier descriptors with a reason, rather than
an invented occupied/empty division. Missing occupied or empty orbitals likewise
remain missing. A negative non-Aufbau gap generates a warning.

Native open-shell xTB 6.4 supplies one spatial array rather than verified separate
alpha/beta spectra, so it is labeled `spin_unresolved`; no spin channels are
invented. Actual unrestricted-channel validation uses the PySCF export contract.

Orbital eigenvalues depend on the Hamiltonian, basis, geometry, spin and solvent.
They are not universally accurate ionization energies or electron affinities,
and their difference is neither a fundamental charge gap nor an optical excitation
energy. ΔSCF ionization/attachment calculations were not performed and no such
descriptors are fabricated. The actual xTB output puts total energy in hartree
and orbital energies in eV; those units are represented separately.

| Quantity | Definition | Stored/derived units and scope |
|---|---|---|
| Total electronic energy | External SCF/SCC energy including explicitly reported corrections | Raw Eh or eV with provenance; never called solution free energy |
| Atomic charge | Named external population analysis, mapped by atom index and label | Elementary charge; GFN2 atomic, Mulliken, natural, Hirshfeld and Löwdin schemes are distinct identifiers |
| Donor/metal charge | The mapped atom's charge from the requested scheme | Missing scheme remains missing; atom labels do not imply experimental observability |
| Dipole | μ = ΣA ZA RA − ∫rρ(r)dr, with the source's ECP convention | Source Cartesian vector and origin retained; magnitude in Debye; charged-system origin dependence warned |
| Static polarizability | αij = ∂μi/∂Fj at zero field | Full tensor in atomic units or Å³; αiso=Tr(α)/3 |
| Polarizability anisotropy | sqrt(3/2) times the Frobenius norm of α−Tr(α)I/3 | Å³; complete raw tensor; static tensor must satisfy symmetry validation |
| ESP | Potential for a +1e test charge at explicitly supplied points | Eh/e; min/max/arithmetic mean over those points only |
| Bond order | External named Wiberg or Mayer matrix entries | Dimensionless mapped pairs; omitted entries are missing, not zero |

Conversions use 2022 CODATA-derived constants: 1 Eh = 27.211386245981 eV;
1 atomic dipole = 2.541746471473254 D; a0 = 0.529177210544 Å and
1 atomic polarizability volume = a0³ Å³. The latter is the conventional
polarizability volume, not SI C·m²/V. Independent decimal and tensor fixtures
check the conversions.
[NIST atomic-unit constants](https://physics.nist.gov/cuu/Constants/)

The new PySCF demonstration obtains α from six independently converged ±10⁻⁴ au
field SCFs, αij≈[μi(+Fj)−μi(−Fj)]/(2Fj). Raw tensors and field results are saved.
They are not silently symmetrized. Convergence of each SCF is necessary but not
sufficient for a reliable derivative. A failed tensor check quarantines the
response rather than weakening the parser's tolerance. ESP uses six fixed
Cartesian points 3 Å from the donor (water fixture: atom 0), restricted to
all-electron calculations. This sparse, orientation-dependent sample is not a
surface ESP, rotational invariant, or a prediction-ready universal feature.

Within the accepted numerical symmetry tolerance, opposite off-diagonal entries
can still differ slightly. The implemented Frobenius definition uses the complete
raw tensor and is invariant under an orthogonal change of axes. Initial reference
checks used a three-off-diagonal shortcut that assumes exact symmetry and differed
by about 2.7e−6 Å³ on refined P(iPr)3. The independent general identity
αanis²=1.5 Σij αij²−0.5 Tr(α)² resolves that reference assumption without modifying
Rust, the raw tensor or any tolerance. This response sensitivity is not a claimed
physical accuracy bound.

The source Lu ESP descriptors use different density isosurfaces for free/PdL
and PdL2, so they are not merged with each other or with the fixed-point ESP.
tmQM's published polarizability uses a GFN2/D4 model, not the same DFT response;
its natural metal charge is not a Mulliken charge.
[tmQM methods](https://doi.org/10.1021/acs.jcim.0c01041)

## Validation and provenance contract

`ElectronicResult` carries schema/program/version/method/basis/ECP/dispersion/
solvent, identity, coordinate SHA-256, charge, multiplicity, represented-electron
count, atom numbers/labels, units and convergence. Represented electrons account
for an effective-core Hamiltonian; nuclear charge is not blindly equated to the
number of explicitly represented electrons. Validation checks dimensions,
finite values, unique labels, charge sums, orbital occupation sums, spin-channel
electron counts, parity, reported-gap consistency, nonduplicate bond pairs and
tensor symmetry. Errors have code/field/message; absent optional properties have
`None`, serialized as null.

`FeatureRequest` binds electronics to the exact XYZ bytes by SHA-256, checks atom
order and identity, and matches complex charge/multiplicity. CRLF is preserved:
two publisher XYZ files correctly failed an early newline-normalized import and
passed after preserving their original bytes. No coordinates or historical
records were altered to make the hashes match.

`FeatureRow` stores the full validated electronic result plus a deterministic
ordered feature map. Each feature has value, unit, source and optional numerical
error bound. Geometric uncertainty bounds do not include uncertainty in electronic
method, radii, molecular identity or geometry. Molecular energy is not silently
used as an affinity or response. Raw atomic features can have different shapes
between molecules; predictive panels use explicitly selected scalar features.

Orbital energies, dipoles and polarizabilities describe the **entire calculated
molecule or complex**. Selecting L1-only steric occupancy does not partition its
quantum orbitals into a ligand-only result. Donor/metal charges are mapped atomic
quantities within that full calculation. Thus PdL2 prediction panels combine
L1 occupancy with whole-PdL2 electronic features; all-ligand occupancy is a
separate geometric result. No arbitrary orbital or ESP fragment decomposition
is performed.

## Geometric mathematics

For selected atom spheres Si=B(ri,si), metal/virtual center m, radius R and region
Ω, VΩ = ∫B(m,R)∩Ω 1[x∈∪i Si] dx. Total %Vbur = 100V/(4πR³/3).
Regional percentages use the volume of their own quadrant/octant as denominator;
regional absolute volumes sum to the total. Accessibility is 100 minus the
corresponding occupancy percentage. It describes empty volume in the declared
region, not a substrate trajectory, reaction barrier or solvent-accessible area.

Certified integration returns lower/upper bounds enclosing the union volume for
the **represented spheres**, midpoint, half-width, budget and target status.
Budget exhaustion does not invalidate an enclosure; it prevents claiming that
the requested tolerance was reached. Radius profiles repeat this definition for
each declared R. Input XYZ coordinates/radii retain existing f32 representation;
continuous integration works on their promoted values.

For a unit metal-to-donor axis u and positions relative to m, raw L=maxi(ri·u+si),
B5=maxi(||ri−(ri·u)u||+si), and continuous B1=minθ maxi(ri·vθ+si), where vθ runs
over unit transverse directions. The production sampled B1 convention remains
available and is used in the fixed predictive panel. The historical coordination
interface adds 0.40 Å to L; the new raw explicit-axis API does not. Sterimol uses
unscaled radii and includes H here; volume uses 1.17-scaled radii and excludes H.

Distances dij=||ri−rj|| and donor–metal–donor angles use the normalized dot product.
A bite angle is such an angle between donors in the same ligand instance. CN2
reports departure from 180°. CN4 reports RMS disagreement of the sorted six
angles from [90,90,90,90,180,180] or six tetrahedral 109.4712° angles. These are
declared-descriptor distances, not a unique structural assignment or a general
continuous-shape-measure implementation.

## Ensembles and batch execution

Complete-case minimum, maximum, arithmetic mean, population SD and range are
computed per feature. If any state lacks the feature, its ensemble statistic
remains missing with an observed count. Weighted means accept validated supplied
populations or an explicitly labeled electronic approximation
wi∝exp[−(Ei−Emin)/(kBT)]. No zero-point, entropy, degeneracy, solvent or
standard-state correction is implied. Species, atom correspondence, feature
definitions and electronic methods must agree. PdL and PdL2 cannot be pooled.

The tested weighting uses 298.15 K as a declared descriptor convention, whereas
the verified source1 reaction was measured at 80 °C. It is not a reconstruction
of reaction-temperature solution populations. This mismatch, together with
missing free-energy corrections and incomplete sampling, limits H4.

Rust Rayon batches preserve input order and return a structured result per item.
Python releases the GIL once around the native batch. Quantum jobs independently
set thread limits to avoid nested BLAS/OpenMP oversubscription.
