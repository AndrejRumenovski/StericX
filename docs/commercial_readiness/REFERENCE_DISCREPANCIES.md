# Reference discrepancy register

Categories: **1** confirmed StericX defect; **2** confirmed reference defect;
**3** scientific convention; **4** numerical approximation; **5** input/mapping;
**6** unresolved. Multiple causes may apply. This register preserves original
disagreements even when later code supplies an explicit alternative. The campaign
does not alter kernels or tolerances merely to obtain agreement.

| ID / quantity | Classification and evidence | Resolution, affected scope and migration |
|---|---|---|
| R01 Kraken inferred topology | **5,6.** Ligand 1281 conformers 54235/54241 and ligand 1907 conformers 63291–63296 have a fourth close contact under the 1.3× covalent-radius heuristic; supplied SDF/primary connectivity has three neighbors. Eight donor cases cause sixteen operation errors in the inference lane. | Prefer verified explicit bonds/neighbors. Explicit topology removes operation errors but the eight disagreement records remain. Do not change a universal cutoff to fit these eight geometries or drop them from validation. |
| R02 Historical symmetric PH3/1299:54318 rejection | **1, previously corrected.** A valid symmetric finite-volume result was rejected because regional anisotropy was zero. Independent lattice result establishes valid volume and zero asymmetry. | Already fixed before this baseline; preserved in geometry remediation tests. Valid zero is not an error sentinel. Current campaign does not change the reference fixture. |
| R03 Sterimol B1 angular sampling | **4,3.** Native 360 one-degree support, endpoint-inclusive external grids and transverse phases differ. Continuous high-precision references bound sampling bias. | Use matching sample counts/frame or explicit continuous support, and report method. Historical twelve-molecule 0.01-Å gate retains Morfeus trimethylphosphine error 0.012548 Å and DBSTEP triphenylphosphine error 0.015544 Å. Neither failure justifies a universal accuracy ranking. |
| R04 B5 sampling and DBSTEP alignment | **4.** Native B5 is analytic radial support; inspected Morfeus implementation samples angular support. DBSTEP alignment rounds to eight decimals. | Matched kernel comparison uses the unrounded projection and preserves upstream rounded values separately. Initial false B5-equivalence assumptions and failed runs remain archived. |
| R05 Directional L | **3.** Native raw L=max(z+r), while classic DBSTEP uses max(\|z\|+r). Atoms behind an explicit metal can cause large differences. High-level coordination convention adds 0.40 Å. | Set origin/axis/correction and compare the same definition. Independent directional projection confirms native L; no kernel correction is justified. Raw Rust calls do not add the correction. |
| R06 Virtual versus explicit centers | **3,5.** Negative sum of unit donor-bond vectors is not a measured metal center, electronic lone pair or sum of raw displacements. Planar geometry may leave the sign ambiguous. | Explicit metal/center APIs avoid inference. Record donor indices, bonds, center and structure origin. Invariance does not establish the chemically relevant species. |
| R07 Library versus front-end center distance | **3, compatibility hazard.** Low-level volume default is 2.1 Å; modern descriptor CLI/Python uses 2.28 Å. | Preserved deliberately; pass an explicit configuration across interfaces. Unifying silently would change historical outputs. No cross-interface equality claim with unmatched defaults. |
| R08 Atomic radii and H | **3,5.** Bondi-style limited table, scale 1.17 for volume, unscaled Sterimol, H excluded for default volume but included for topology/Sterimol. Other packages may use other tables/policies. Unknown elements fall back to unvalidated values. | Match radii and atom masks explicitly. The fallback is not an established metal/periodic-table model; restrict supported chemistry or supply justified radii. |
| R09 Finite volume grids / DBSTEP domain | **4,3.** Sphere-node lattice, native DBSTEP clipping and floating-point predicate order differ. Density is Å³ per point, not a linear spacing. | Common-node occupancy comparisons and native package workflows are separate lanes. Preserve both; neither finite grid is a continuous accuracy certificate. Original full-volume references and 69 common-node cases remain valid within their convention. |
| R10 Regional conventions | **3,4.** Quadrant/octant ordering, plane choice, near=negative Z and own-region denominators affect outputs. Finite regional sums can differ from separately normalized total on odd grids. | Use reported axes/plane identity and definitions in the specification. Continuous region volumes add mathematically; finite estimators do not inherit exact additivity. |
| R11 Kraken historical extrema | **5,6.** Independent contemporary Morfeus on the same 31,721 geometries closely agrees with native pyramidalization, but also differs from published extrema. Historical ensembles/geometries/neighbor conventions cannot be fully recovered. | Keep all extrema residuals and source provenance. Do not attribute every difference to f32 or substitute a current geometry for the historical one. No universal Kraken identity claim. |
| R12 Pyramidalization conventions | **3,5.** Nearest-three versus explicit connectivity changes neighbors; native mean signed alpha is not Morfeus's separate Gavrish P_angle. Inverted-pyramid correction is explicit. | Compare matching neighbors and quantity. Current degeneracy checks and analytical planar/tetrahedral/orthogonal fixtures remain. |
| R13 Certified versus finite volume | **3,4.** Continuous Lebesgue integral and finite lattice count are distinct targets. Midpoint refinement is nonmonotone on nonsmooth unions. | Bounds apply only to the declared continuous method; never relabel a grid residual as a certificate or force the continuous answer toward a grid value. |
| R14 Eighteen stringent total targets | **4, numerical work/rounding limitation.** Original certified chord method misses ten triangle-free unions and eight extreme-underflow variants at original settings. | Separately selectable geometric proof/subnormal specialization meets all eighteen without changing inputs/tolerance. Original failures retained; general clipped/triple-overlap cases still use the budget-limited fallback. See numerical-limit replay. |
| R15 Four stringent regional targets | **4, unresolved requested precision within budget.** Same three-sphere geometry at 1e−8 Å³ and budgets 4/32/1024/16384 returns valid bounds with false target flags. | Retain false status; expanded-budget and separately labeled practical-tolerance investigation is in NUMERICAL_ASSURANCE. No unsupported estimate is called certified to the requested accuracy. |
| R16 Polarizability reference shortcut | **2, reference-controller assumption.** Three-off-diagonal formula assumed exact tensor symmetry; the validated raw tensor is symmetric only within tolerance. Difference about 2.7e−6 Å³ on refined P(iPr)3. | General identity 1.5Σαᵢⱼ²−0.5Tr(α)² independently matches native Frobenius anisotropy. Raw tensor, Rust kernel and symmetry tolerance unchanged; original failed reference retained. This is not a confirmed PySCF defect. |
| R17 XYZ newline / electronics correspondence | **5.** Newline-normalized imports did not match SHA-256 of two original CRLF XYZ files. | Preserve exact source bytes. No atom geometry or recorded hash was rewritten to force admission. Mismatch remains an explicit error. |
| R18 Electronic units, spin and schemes | **3,5.** Native xTB total energy is Eh, orbitals eV; open-shell spatial arrays are not spin-resolved spectra. Charges and polarizabilities from different methods/schemes are not interchangeable. | Preserve provenance, channels, units and missingness. Compare external extraction against same artifacts, not a solver calculation or unlike Hamiltonian. Fractional occupations remain unavailable frontiers. |
| R19 Experimental response/source conflicts | **5,6.** One Sonogashira source value 3.853 vs 3.833; nickel hDA printed energy/ee and stereochemical mapping issues; incomplete external mapping. | Frozen primary analyses and separately labeled sensitivities remain. See EXPERIMENTAL_EVIDENCE; no reference fixture is silently corrected and no general predictive claim follows. |

## Supporting records and reproduction

- [Original Kraken dossiers](../scientific_accuracy_audit/kraken/REPORT.md),
  [accepted geometry corrections](../scientific_remediation/geometry/RESULTS.md),
  and [current scientific audit](../ultimate_engine/SCIENTIFIC_AUDIT.md) establish
  the distinction between historical defects and remaining conventions.
- [Continuous Sterimol/external comparisons](../ultimate_engine/NUMERICAL_ACCURACY.md)
  retain all 39 analytical/random/molecular inputs, the failed comparison
  assumptions, the unchanged tolerance and twelve-molecule supplement.
- [Electronic/coordination validation](../coordination_electronics/ELECTRONIC_VALIDATION.md)
  retains 4,126 electronic comparisons, 80 geometric cases, complete outliers and
  the two full reference runners' `scientific_pass=false` statuses.
- [Original numerical failure analysis](../experimental_validation/NUMERICAL_FAILURE_ANALYSIS.md)
  gives mathematical proofs and original input/budget/tolerance identities.
  [Fresh independent checks](NUMERICAL_ASSURANCE.md) do not overwrite it.
- [Historical replay receipt](results/historical_exact.json) establishes exact
  preservation of 128,021 outputs. Equality with an old implementation does not
  resolve its chemical assumptions or prove independent physical correctness.

Same-center analytic L/B5 on the 31,721 topology-mapped conformers historically
has maximum errors 1.314e−6/6.984e−7 Å; the 573-case matched-default Morfeus
volume comparison has a 0.16874 percentage-point maximum difference. Those are
specific historical datasets/conventions, not production error bounds for
arbitrary molecular inputs. Fresh current-source numerical and API checks are
reported separately. No new scientific kernel correction was required by the
commercial campaign's added independent cases.
