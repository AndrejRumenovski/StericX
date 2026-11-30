# Quantum geometry and electronic-structure study

The calculations test specified representations and numerical extraction. They
do not establish catalytic intermediates, a general transition-metal method, or
solution free energies. No optimized structure has a vibrational minimum
certificate. A converged optimizer alone is never labeled a confirmed minimum.

## Method selection and preserved inputs

GFN2-xTB 6.4.0 provides inexpensive source-seeded and conformer screening. Its
self-consistent electrostatics and D4 contribution are part of the Hamiltonian;
the descriptor parser does not add an extra dispersion energy. Neutral singlets
are explicitly declared for the free phosphines and Pd(0) models. xTB uses `--uhf
0`, `--chrg 0`, `--gfn 2`, `--opt tight` where optimized, and `--json`. Thread
counts are explicitly limited. Transition-metal performance is not inferred
from successful organic-water fixtures.
Native logs retain the default electronic smearing temperature of 300 K and
accuracy setting 1.0. This electronic-temperature parameter is distinct from
the temperature used for approximate conformer weighting or the reaction bath.
[GFN2 method paper](https://doi.org/10.1021/acs.jctc.8b01176)

The prospective DFT subset is P(iPr)3 free/PdL and crystal Ni(dppe)Cl2. PySCF
2.15.1 uses density-fitted PBE or TPSSh, def2-SVP, D3(BJ), grid level 3 and an
SCF energy threshold of 10⁻⁹ Eh with 100 cycles. Pd uses the def2 ECP removing
28 core electrons; Ni remains all-electron. Calculations use two threads and
a 2,000 MB PySCF memory setting. That setting is not a measured hard memory cap.
Gas-phase results are the primary computational comparison. PBE/TPSSh Ni
singlet/triplet calculations use exactly the same C150 crystal coordinates.
They assess vertical spin/method sensitivity, without an orbital-stability
analysis or an adiabatic spin search.

The geomeTRIC 1.1.1 optimization limits are 60 steps, ΔE=10⁻⁶ Eh, RMS/max gradient
3×10⁻⁴/4.5×10⁻⁴ in atomic units and RMS/max displacement 1.2×10⁻³/1.8×10⁻³ Å.
Each prospectively selected DFT job has a 1,800 s process timeout. Failed jobs
and incomplete logs remain available. Source methods, these new calculations,
and the refined finite-field calculation have separate provenance.

## GFN2 results and admission

| Calculation lane | Attempts | Converged | Admitted and interpretation |
|---|---:|---:|---|
| Published Lu geometry single points | 51 | 51 | All calculation/geometry audits pass; P(sBu)3 still excluded from cross-representation prediction |
| Source-seeded Lu tight optimization | 9 | 9 | All nine preserve mapped topology and encoded stereochemistry |
| ETKDG-seeded PdL optimization | 48 | 48 | 40 admitted states, 15 ligands; two connectivity conflicts and six additional short-contact exclusions |
| Crystal Ni(dppe)Cl2 optimization | 1 | 1 | Ligand graph/donor screen passes; geometry differs materially from crystal |
| Isolated crystal-extracted dppe optimization | 1 | 1 | Excluded from matched analysis: distance-inferred P–P connectivity conflict |
| P(iPr)3 free/PdL/PdL2, ALPB THF optimization | 3 | 3 | All three pass; solvent sensitivity only |

GFN2 converges 62 new optimizations in these lanes; convergence is distinct from
admission. The 51 source single points take 8.60 s summed process wall time;
the nine source-seeded optimizations take 51.27 s. The 48 generated-state jobs
sum to 196.89 s of job wall times and run in two workers. Their overlapping
`RUSAGE_CHILDREN` differences must not be summed as exclusive per-job CPU time.
These timings were collected during ordinary workstation activity.

For the Ni model, GFN2 gives Ni–P ≈2.11486 Å and Ni–Cl ≈2.10680 Å, compared
with 2.13458 and 2.19875 Å in C150. This discrepancy warns against equating an
isolated semiempirical geometry with a packed crystal. It does not establish
which geometry is more appropriate for an unmeasured catalytic condition.

The generated PdL contact rule is fixed before ensemble prediction: preserve
organic graph/stereochemistry, require the declared Pd–P distance within the
broad 1.8–2.9 Å rejection screen, and quarantine additional Pd–C distances
below 2.2 Å. Short contacts may indicate interactions, rearrangements or an
inadequate model. Their distance alone does not prove a new bond or mechanism.
All 48 outputs, including exclusions, are retained.

## Electronic response and numerical failure

The free P(iPr)3 PBE-D3(BJ)/def2-SVP geometry converges. Its original six-field
response has individually converged SCFs but tensor asymmetry about 0.123 au;
Rust rejects the whole electronic export under its unchanged symmetry rule.
The optimizer result remains a converged geometry, separately from that failed
response. No rejected response enters a predictive panel.

A single locked refinement keeps that optimized geometry and ±10⁻⁴ au fields,
using SCF energy 10⁻¹² Eh, gradient 10⁻⁸, grid level 4 and 150 cycles. It takes
828.45 s process wall time and has maximum tensor asymmetry 0.0001091 au. The
raw tensor passes without symmetrization. Independent NumPy arithmetic confirms
αiso=19.13778 Å³, anisotropy=4.32604 Å³, dipole=1.16703 D, HOMO=−4.91566 eV,
LUMO=+0.47002 eV and orbital gap=5.38567 eV. These are method-specific values,
not experimental electronic constants. No field-size or basis convergence study
is claimed. The original and refined tensors, all six field SCFs, settings,
raw energies and independent-check failures are preserved.

The six-point ESP demonstration is intentionally excluded from prediction. Its
fixed Cartesian shell is orientation dependent and can approach an atom, causing
a large potential. It is not a density-surface average. Polarizability, ESP and
the representative DFT calculations cover too few matched ligand identities
to enter the 390-observation comparative models; those use the uniformly
available GFN2 single-point electronic panel.

ALPB THF is a sensitivity calculation, not a substitute for the actual
diisopropylamine reaction environment. Comparisons change both solvent treatment
and relaxed geometry. Neither an ALPB electronic energy nor a gas-phase
electronic Boltzmann weight is a solution free energy or equilibrium population.
Electronic and geometric method differences must remain visible in every join.

## Failed palladium optimization and distinct single point

The P(iPr)3–Pd optimization reaches its original 1,800 s timeout without satisfying
the displacement/energy criteria. The last recorded step has RMS/max displacement
0.003080/0.007016 Å and ΔE=−1.220×10⁻⁶ Eh, despite small gradients. Its complete
geomeTRIC XYZ trajectory was recovered from the actual temporary working
directory and checksummed before cleanup. The final frame preserves the organic
graph and mapped stereochemistry, with Pd–P=2.18157 Å and nearest Pd–C=3.39976 Å.
It is **not admitted as an optimized structure**. No threshold is relaxed and
no partially converged energy is promoted into the predictive panel.

A separate follow-up PBE-D3(BJ)/def2-SVP single point uses the **original published
PdL coordinates**, not the failed final frame. It converges in 70.14 s process
wall time. Its distinct input hash, calculation label and 600 s prospective
timeout are recorded in `pd_source_sp_v1/lock.json`. This supplies a higher-level
electronic comparison at fixed source geometry; it does not rescue or relabel
the failed geometry optimization.

## Numerical SCF strategy investigation

The initial Ni singlet DIIS iterations show large nonmonotonic energies and
orbital gradients. A separate, bounded CIAH second-order pilot is registered
after observing that numerical difficulty. It keeps the original C150 geometry,
neutral singlet, PBE-D3(BJ)/def2-SVP Hamiltonian, grid and 10⁻⁹ Eh threshold;
only the SCF solver changes, with at most 40 macroiterations and a 600 s process
limit. The original adapter and exact modified adapter are retained separately.
This is an exploratory solver experiment, not outcome-guided chemistry or a
change to the predictive data. PySCF documents DIIS alternatives, damping and
CIAH as convergence strategies. Convergence to one SCF solution would still not
prove orbital stability or the global electronic ground state.
[PySCF SCF methods](https://pyscf.org/user/scf.html#converging-scf-iterations)

After profiling the first Ni job, the remaining three independent Ni calculations
are rescheduled concurrently at two threads each, with identical geometry,
Hamiltonians, spin declarations, thresholds and per-job limits. The original
queue's short administratively interrupted attempts are preserved and must not
be counted as chemical/SCF convergence failures. The new controller waits for
the original Ni singlet and the CIAH pilot before starting its six-thread batch.
Its aggregate child CPU counter is valid; overlapping per-job child CPU deltas
are not exclusive. This scheduling change does not change molecular features
or select a favorable electronic state.

The original Ni singlet DIIS calculation converges after 40 iterations, taking
919.79 s process wall time. Its canonical export passes the independent Rust/
NumPy electronic checks. The CIAH pilot reaches its 600 s limit without a
converged export and is not retained as a replacement. The different time limits
and unfinished pilot do not establish a general solver speed ranking. No pilot
energy is treated as a converged electronic result.

## Accepted representative DFT electronic results

These are singlet calculations with def2-SVP and D3(BJ). Total energies belong
to different species and/or Hamiltonians and are **not** a relative stability
ranking. The free-phosphine row uses the refined grid/SCF settings at its new
optimized geometry; the Pd row uses unaltered published coordinates; both Ni
rows use the same unaltered C150 crystal geometry.

| System and functional | Total energy, Eh | HOMO, eV | LUMO, eV | Orbital gap, eV | Dipole, D |
|---|---:|---:|---:|---:|---:|
| Free P(iPr)3, PBE refined response | −695.9498635623 | −4.91566 | +0.47002 | 5.38567 | 1.16703 |
| Pd–P(iPr)3, PBE source single point | −823.8881611549 | −3.83487 | −1.60683 | 2.22804 | 1.70017 |
| Ni(dppe)Cl2, PBE singlet | −4112.8202572106 | −4.12682 | −2.32716 | 1.79967 | 9.26592 |
| Ni(dppe)Cl2, TPSSh singlet | −4115.2933365377 | −4.92179 | −1.85178 | 3.07001 | 9.88292 |

Changing PBE to TPSSh at the same Ni geometry changes the orbital gap by about
1.27034 eV and the dipole magnitude by 0.61700 D. This is electronic-method
sensitivity, not a demonstrated accuracy improvement. The TPSSh singlet converges
in 1,335.65 s process wall time in the three-job concurrent batch. These restricted
singlet exports do not report a calculated spin-squared value; a missing value
is not replaced with an invented measurement.

At the **identical PdL source-coordinate hash**, GFN2 gives HOMO/LUMO
−8.73824/−3.77984 eV, gap 4.95840 eV and dipole 3.28403 D, versus the PBE
values above. Thus replacing the electronic method alone materially changes
these features. GFN2 atomic and PBE Mulliken charges retain different scheme
names and are not treated as interchangeable estimates. Neither method is
selected as more accurate from this one uncalibrated comparison.

## Final convergence disposition

The PBE and TPSSh triplet jobs both time out after 1,800.30 s. Their last complete
iterations are 34 and 16, with orbital-gradient norms 1.38 and 1.95, respectively;
neither is a converged SCF result. No triplet electronic export, spin expectation
or singlet–triplet energy gap is fabricated. The fixed-geometry spin-state
comparison is **not evaluable**. This failure concerns this initial guess, solver,
settings and resource limit; it does not prove that either functional can never
describe a Ni triplet. The three-job batch costs 1,800.37 s elapsed and 9,268.14 s
aggregate child CPU, with a 2,696,012 KiB cumulative child RSS high-water mark.
Per-job CPU differences overlap and must not be added again.

Across completed new DFT calculations, five canonical exports exist: four are
admitted and the original free-phosphine response is rejected. Adding the real
water/OH validation fixtures gives seven independently checked exports, six
accepted and one rejected. The palladium optimization, both Ni triplets and
CIAH pilot have retained timeout records; three short queue interruptions are
administrative reschedules, not additional scientific failures. Structural and
electronic admission remain distinct throughout.

## Solvent and ESP sensitivity

The following changes are ALPB THF minus gas for separately relaxed P(iPr)3
models. They combine geometry relaxation and solvent treatment; they do not
isolate either contribution or validate the experimental amine environment.

| Representation | ΔL, Å | ΔB1, Å | ΔB5, Å | Δ%Vbur, pp | Δdipole, D | Δorbital gap, eV |
|---|---:|---:|---:|---:|---:|---:|
| Free | +0.00463 | +0.01345 | +0.00273 | +0.06523 | +0.06127 | −0.01111 |
| PdL, selected ligand | +0.02486 | +0.00124 | +0.00771 | −0.41988 | +1.25739 | +0.19919 |
| PdL2, selected ligand | +0.01247 | −0.00107 | +0.01130 | −0.93237 | −0.00376 | +0.13743 |

The refined free-phosphine ESP shell comes within **0.32390 Å of an atom** at
one fixed-axis sample. This explains why its large maximum is not a robust
molecular-surface descriptor. The coordinates and nearest-atom distances are
retained in the integration audit; ESP remains excluded from predictive scoring.
