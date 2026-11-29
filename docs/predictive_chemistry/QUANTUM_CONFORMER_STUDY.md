# Quantum conformer study

The campaign completed 51 successful GFN2-xTB optimizations and four converged
PBE/def2-SVP single-point refinements. All 51 optimized structures passed the
implemented connectivity and mapped relative-stereochemistry checks. These are
electronic-structure calculations, not measurements of solution conformer free
energies, and optimization convergence is not a vibrational minimum certificate.

The new subset was selected from source identities before model fitting:
Kraken 21, 80 and 79 are the three smallest eligible older non-Buchwald ligands;
15, 62 and 64 are the three largest. The six biaryl ligands omitted in the 2023
source were excluded before this selection. A separate historical diagnostic
subset comprises 401, 1058, 2063, 723, 785 and 2062. Its outcomes were already known.

| Preparation | Actual scope | Interpretation |
|---|---|---|
| A, original published library | Original four-decimal SDF geometries, independently retained | Source describes a CREST/xTB and DFT preparation workflow. Per-state energies were not recovered for these exports; first conformer ID is not called the lowest-energy state. |
| B, ETKDGv3/MMFF94 | 20 embedding attempts per new ligand, seed 20261129; 89 embedded candidates and 44 retained states | 0.25 Å heavy-atom RMS pruning before/after MMFF optimization; 2,000-iteration limit; encoded chirality enforced. All individual inputs, convergence statuses, duplicates and energies are preserved. |
| C, GFN2-xTB gas | 26 optimizations on at most five MMFF-selected states per new ligand; 21 additional historical jobs | After optimization, new ligands retain 23 distinct states using the same RMS threshold. Historical published and source-generated lanes remain separate. |
| C solvent sensitivity | Four additional ALPB(THF) optimizations, two states each for 21 and 80 | THF matches a solvent component of the Suzuki experiments but does not model aqueous KF, Pd, substrates or the catalytic environment. |
| D, DFT refinement | Two xTB geometries each for 21 and 80, PBE/def2-SVP | Restricted, density-fitted, gas-phase single points. No DFT geometry optimization, entropy, dispersion correction or continuum solvation is implied. |

Installed xTB 6.4.0 was available locally; CREST 2.12 was detected but not used
for a new exhaustive search. The executable named `orca` was the accessibility
screen reader, not a quantum chemistry program. A separate free local Python
environment installed PySCF 2.15.1; it did not change the repository's analysis
environment. No paid compute or service was used.

xTB settings: neutral closed-shell inputs, charge 0, unpaired electrons 0,
GFN2 parameterized basis, `--opt tight --cycles 250 --iterations 250`, electronic
temperature 300 K, one thread, 900 s cap/state. The tight thresholds are energy
change 10⁻⁶ Eh and gradient norm 8×10⁻⁴ Eh/bohr. Accepted results require both a
successful process and the explicit optimization-converged marker. Full-precision
`xtbopt.xyz` and printed energies are retained. Descriptors use separately saved
four-decimal SDF coordinates; the measured serialization displacement is retained
per state. This small representation error is not called zero energy uncertainty.

DFT settings: PySCF RKS PBE, def2-SVP basis, automatic density-fitting auxiliary
basis, grid level 3, SCF tolerance 10⁻⁹ Eh, at most 100 SCF cycles, two threads,
2 GB configured memory and one-hour cap/state. Actual process wall times were
30.42, 29.13, 30.90 and 32.39 s. All four converged. Within the two-state samples,
the PBE energy gaps are 0.01883 kcal/mol for 21 and 0.36958 kcal/mol for 80.
These small calculations do not validate PBE as a quantitative conformer-energy
reference; they show that even rankings of near-degenerate states depend on method.
For ligand 80, the two states reverse order: the second selected state is lower
by 0.520 kcal/mol at xTB but higher by 0.370 kcal/mol at PBE. Ligand 21 also
reverses a near-degenerate xTB ordering. Neither two-state comparison establishes
which ordering is correct in solution.

Actual xTB subprocess wall times sum to 86.15 s for the 21 historical jobs,
61.63 s for 26 new gas jobs, and 1.66 s for four solvent jobs. Historical
heavy-atom displacements span 0.072–1.572 Å; new gas displacements span
0.031–1.083 Å. These compare each optimized geometry with its own starting
geometry, not a fitted experimental structure. An initial controller failed
after its first historical optimization because of path handling; that directory,
successful underlying calculation and controller are preserved separately.

Geometry acceptance checks mapped signed volumes at encoded centers and P,
relative biaryl sectors, and covalent connectivity inferred at a 1.3 radius factor.
These checks can reject rearrangements but are not an independent assignment of
absolute axial chirality. Post-xTB duplicates use symmetry-aware heavy-atom RMS
below 0.25 Å after proper rotation; states with similar energies alone are not
merged. Properly distinct mirror-related conformers can remain energetically
degenerate. Every enumerated state has degeneracy one, with no added multiplicity.

Boltzmann weighting uses relative energies and R=0.0019872042586408316
kcal mol⁻¹ K⁻¹. Native Rust weights at 298.15, 353.15 and 400 K were independently
checked; sensitivity also examines 343.15, 363.15, 383.15 and 393.15 K. The
new gas ensembles have 298 K effective state counts of about 3.82, 1.71, 2.77,
2.00, 4.98 and 3.98 for 21, 80, 79, 15, 62 and 64. These are mathematical
populations under the stated energy model, not solution population estimates.
The analysis stores 2,000 uniform relative-energy perturbations within ±0.5 and
±1 kcal/mol for each ensemble/temperature, seed 20261129, and the resulting
descriptor intervals. Missing entropy, degeneracies and incomplete searches
are larger conceptual limitations than the precision of the printed energy.

For the new xTB ensembles at 298.15 K, the 95% descriptor ranges under the
specified ±1 kcal/mol uniform perturbation have buried-volume widths of 0.654,
1.375, 0.225, 0.086, 0.030 and 1.571 percentage points for 21, 80, 79, 15, 62
and 64. Ligand 80's L range is 1.143 Å wide. These are simulation sensitivities
to an assumed perturbation distribution, not confidence intervals for real
solution populations. They show that energy uncertainty can exceed numerical
integration uncertainty even within a small fixed conformer set.

The matched-geometry H2 diagnostic compares MMFF94 and xTB weights on exactly
the same retained xTB geometries. Nested leave-family-out ridge on the six new
ligands gives RMSE **3.545** versus **3.754 kcal/mol**, respectively; both R²
values are negative. The paired xTB-minus-MMFF RMSE difference is **+0.209**,
with descriptive three-family bootstrap interval **[−0.335, +0.573]** and exact
one-sided family sign-flip p=0.625. This is an unfavorable point estimate with
very limited precision. It does not support predictive improvement from quantum
weighting, and does not prove that better energies are chemically irrelevant.

Original, generated, optimized, solvent and DFT states are separately identified.
No pooled energy zero crosses ligand identities or electronic-structure methods.
No frequency calculation was performed, no entropy term was fabricated, and the
lowest-energy isolated ligand is not assumed to be the catalytic conformation.
Raw evidence, native descriptor reductions, temperature/energy perturbations and
small-subset predictions are in `quantum_results_v1/results.json`; reproduction
controllers are `generate_conformers.py`, `quantum.py`, `dft.py`,
`prepare_quantum_analysis.py` and `analyze_quantum.py`.
