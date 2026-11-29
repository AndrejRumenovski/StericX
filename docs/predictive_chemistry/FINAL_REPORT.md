# StericX predictive chemistry campaign

**Conclusion:** StericX supplies reproducible geometric descriptors with useful
retrospective associations in some catalytic-selectivity tasks. This campaign
does **not** establish general predictive superiority, improved prediction from
quantum weighting, or independently validated benefit from certified regional
descriptors. The registered external experiment could not be evaluated reliably.
Negative predictions, failed calculations and structural conflicts remain part
of the evidence.

The feasible campaign is complete: authoritative sources were investigated,
additional experimental tables were curated, molecular identities audited,
conformers generated and optimized, native Rust descriptors calculated, grouped
models evaluated, numerical uncertainty examined, and historical regressions
replayed. Source access and chemical uncertainty prevent stronger conclusions;
they were not bypassed with guessed measurements or structures.

## 1. Protected baseline

The initial scientific source was `828b03d2dd6b4ec538bbe2e9a6755b362642ff0a`.
[BASELINE.md](BASELINE.md) and `baseline_manifest.json` freeze the tracked
inventory, production files and historical output hashes. Production Rust and
Python binding implementation files were not changed. New functionality lives
in a separate research adapter and analysis controllers.

The earlier Cadge result remains: 11 measured ligands with usable structures,
135 original conformers, single-conformer RMSE 0.850 kcal/mol, ensemble-minimum
RMSE 0.389 and R² 0.724, published steric-reference RMSE 0.378. The paired
family-bootstrap interval [−0.728,+0.044] and exact sign-flip p=0.25 do not
confirm general ensemble superiority. Cadge is outcome-aware historical
evidence, not a new external test.

## 2. Molecular identity

Original publications, the corrected Cadge SI, the original Kraken descriptor
archive and current author structure exports were cross-checked. A formula match
was never treated as a stereochemical identity certificate.

| Historical issue | Finding | Disposition |
|---|---|---|
| 401 | All 15 exported conformers have P handedness opposite the encoded source reference under mapped determinant checks | Conflicting; original geometry retained, excluded from conservative new models; separate generated/quantum diagnostic lanes |
| 1058 | Corrected SI prose/table identifies 1058, while a figure duplicates the 1057 label; exported P handedness is mixed (8 matching, 6 opposite) | Conflicting; no silent correction or absolute assignment |
| 2063 | One of 12 original conformers occupies the opposite mapped axial sector | Conflicting ensemble; connectivity partially verified, absolute axial identity unresolved; separate diagnostic lane |
| 906 | Fresh author endpoint returns HTTP 500; absent from the recovered original workbook | Unresolved and excluded; no fabricated geometry |
| Absolute axial chirality | Relative geometry can be tested, but authoritative absolute labels are incomplete | Not certified by SMILES/formula or optimizer convergence |
| Crystallography | The cited Cadge deposition numbers describe reaction products | They do not resolve ligand P/axial identities |

For the new-source union, **79 ligand IDs and 1,465 original conformers** were
retrieved. There are 77 partially verified identities and two conflicts: 401
and QPhos 330, whose haptic Fe source graph differs from the exported disconnected
representation. Each record stores charge, protonation/formula, fragments,
donor identity, source-to-export mapping and encoded-center checks. The structures
are free ligands; the descriptor metal is virtual.

Among 1,432 non-QPhos conformers, 157 require atom-order normalization for native
ensemble aggregation. The derived lane preserves coordinates exactly after
permutation. Independent distance-inferred connectivity agrees for all 1,432.
These checks support the represented structures, not experimental bottle identity
or a catalytically relevant conformation. See
[STEREOCHEMISTRY_AUDIT.md](STEREOCHEMISTRY_AUDIT.md).

## 3. Experimental evidence

[DATASET_REGISTRY.md](DATASET_REGISTRY.md) records publications, DOIs, methods,
conditions, endpoints, availability, exposure and restrictions. The normalized
table has 325 rows: 140 newly curated measured ligand–reaction rows, 102 reused
historical measurements, and 83 explicitly missing PHOSS cells. Final new-source
models admit **137 observations across 74 unique ligands** after identity
exclusions. Conformers and triplicate analytical readings do not inflate this count.

| Independent endpoint | Source | Measured / modeled | Conditions and limitation |
|---|---|---:|---|
| Suzuki C–Cl/C–O chemoselectivity | Niemeyer et al., [10.1038/nchem.2501](https://doi.org/10.1038/nchem.2501) | 37 / 37 | THF/KF, room temperature, 24 h; retain author Table S11 apparent energy because numerical temperature is not verified |
| Heck regioselectivity | Same source, Table S13 | 24 / 24 | DMA/DIPEA, 90 °C, 24 h; three analytical replicates per ligand, author mean retained |
| PHOSS C assay response | Gensch et al., [10.1021/acscatal.2c01970](https://doi.org/10.1021/acscatal.2c01970) | 41 / 40 | Suzuki coupling, toluene/K3PO4, 110 °C, 20 h; source calls response assay yield but LC formula estimates conversion |
| PHOSS D assay yield | Same source | 38 / 36 | Buchwald–Hartwig coupling, tBuOH/K3PO4, 120 °C, 20 h; not isolated yield |

Here “independent endpoint” means separately modeled reaction/response; it does
not mean all datasets are mutually independent or untouched. Ligands and source
libraries overlap. The aspirational hundreds of **new independent** observations
were not achieved with defensible structure/response joins.

Additional Sigman bisphosphine matrices (63 and 42 unique IDs), a Paton copper
phosphoramidite study, and Jorner's 449-rate SNAr study were investigated. Historical
exposure, published test-set feature selection, incompatible coordination or
response domains, and incomplete structure curation prevent treating them as
additional independent tests here. Unlabeled Kraken libraries are not experiments.

Reported zero assay values remain reported values; blanks remain missing.
Censored selectivities receive no pseudocount. The normalization library requires
documented temperature and kinetic assumptions for new ee/ratio-to-energy
conversion. Source-derived energy values remain distinctly labeled. Heck
replicate SDs span 0.00721–0.30148 kcal/mol, and one printed mean disagrees with
its listed replicates. Suzuki SI response tables also differ. Both source lanes
are retained without outcome-guided repairs.

## 4. Quantum conformers

The fixed new subset comprises 21, 80, 79, 15, 62 and 64, selected by size from
eligible development structures before modeling. Twenty ETKDGv3 attempts per
ligand produced 89 candidates and 44 distinct accepted MMFF94 states. The seed
is 20261129; heavy-atom RMS pruning is 0.25 Å with proper rotations and encoded
stereochemistry checks.

**51 GFN2-xTB optimizations converged and passed the implemented geometry checks**:
26 new gas-phase states, 21 historical diagnostic states and four ALPB(THF)
states. Post-optimization pruning retains 23 new distinct states. All attempts,
duplicates, coordinates, printed energies and process receipts are saved. An
initial controller path failure remains preserved separately.

Four density-fitted restricted **PBE/def2-SVP** single points on two states each
of 21 and 80 converged in PySCF 2.15.1. Ligand 80 reverses the xTB ordering:
a state lower by 0.520 kcal/mol at xTB is higher by 0.370 kcal/mol at PBE.
The 21 ordering is also method-sensitive at near-degeneracy. Neither method is
established as an experimental solution-population reference.

The xTB subprocess wall-time sums are 61.63 s new gas, 86.15 s historical, and
1.66 s solvent. Four DFT processes total 122.84 s. These are small selected
subsets, not exhaustive searches or whole-campaign timing. There are no DFT
optimizations, Hessians, thermal corrections or measured solution free energies.
Electronic weighting, missing entropy, incomplete sampling, degeneracy-one
enumeration and free-versus-coordinated geometry remain major limitations.
Temperature and ±0.5/±1 kcal/mol energy sensitivities are stored.
See [QUANTUM_CONFORMER_STUDY.md](QUANTUM_CONFORMER_STUDY.md).

## 5. Descriptors and numerical relevance

Rust calculates conventional L/B1/B5, total buried volume, pyramidalization,
continuous total/quadrant/octant volumes, radius profiles and ensemble statistics.
Regional summaries measure extrema, asymmetry and occupancy spread across all
three donor-neighbor frames. Radii 3.0, 3.5, 4.0 and 4.5 Å and shell fractions
were selected before fitting. No outcome-selected descriptor was invented.
Definitions, units, tests and limitations are in
[DESCRIPTOR_RELEVANCE.md](DESCRIPTOR_RELEVANCE.md).

The median absolute grid–certified total-volume difference is 0.03564 percentage
point, versus median conformer SD 2.922 points. The default certificate bounds
total volume by at most 0.02784 point. Tenfold tighter integration on three
preselected states changes totals by about 0.006–0.007 point. Replacing only total
volume barely changes predictive RMSE. Regional models can amplify small input
errors, with conditional fixed-fit numerical bounds up to 1.93 kcal/mol or
20.23 yield points. More precise geometry is therefore not automatically a more
reliable chemical model.

Three large-radius first-state panels exceeded the original cell budget. A
locked, tolerance-preserving budget increase completed them. Both the initial
131-observation model results and final 137-observation results are retained;
this retrospective coverage correction is disclosed. The four historical
10⁻⁸ Å³ regional-budget failures were not altered.

## 6. Predictive results and uncertainty

Each endpoint uses outer leave-ligand-family-out validation, grouped inner
selection, and training-only imputation/scaling. The coarse family counts are
4, 4, 9 and 8. Ridge uses the same tuning grid across feature groups; a five-feature
mean-only control accompanies the 25-feature ensemble. Additional OLS, lasso,
elastic net, PLS, random forest and boosting fits remain secondary. All 92 model
specifications and 3,151 predictions are retained.

| Endpoint | Training mean RMSE | Single RMSE | Ensemble RMSE | Regional single RMSE | Radius RMSE |
|---|---:|---:|---:|---:|---:|
| Suzuki, kcal/mol | 2.052 | 1.909 | 1.527 | 16.466 | 1.600 |
| Heck, kcal/mol | 0.867 | 1.340 | 0.670 | 1.749 | 1.313 |
| PHOSS C, percentage points | 32.188 | 28.287 | 30.155 | 43.652 | 28.085 |
| PHOSS D, percentage points | 21.924 | 21.732 | 21.597 | 22.004 | 21.645 |

The two older selectivity tasks favor ensemble statistics; PHOSS C does not.
The four-family selectivity comparisons have exact p=0.0625 despite negative
fixed-prediction bootstrap intervals. They cannot meet the protocol's independent
external-family criterion. The same-dimensional mean control is weaker, and
the larger ensemble panel has greater capacity despite identical ridge tuning.

On six matched ligands, quantum weights on the same xTB geometries give RMSE
3.754 versus 3.545 for MMFF weights: Δ=+0.209 kcal/mol, descriptive family
interval [−0.335,+0.573], exact p=0.625. Both are worse than the training mean.
This does not support H2; it does not prove all quantum-informed ensembles useless.

Certified regional single-state models have severe out-of-domain failures,
including a 102.85 kcal/mol selectivity prediction and −111.24% assay prediction.
They were neither clipped nor removed. Source electronics plus sterics improve
on electronics alone at the point estimate, but do not establish robust external
incremental information. Scaffold splits and a separate conflicting-401 lane
preserve the main qualitative limitations.

MAE, RMSE, R², bias, correlations, residuals, family metrics, coefficient/rank
diagnostics and extrapolation flags are saved. Paired cluster intervals resample
fixed predictions, not the entire dependent fitting procedure. Multiplicity,
few clusters and influential families limit inference. Calibrated prediction
intervals are not justified. See [STATISTICAL_RESULTS.md](STATISTICAL_RESULTS.md),
[model metrics](results/model_metrics.csv), [predictions](results/predictions.csv),
and [paired comparisons](results/paired_comparisons.csv).

## 7. Independent validation and hypotheses

The locked primary external test was the new L33–L62 experiments from Matsuoka
et al., [10.1039/D3OB00398A](https://doi.org/10.1039/D3OB00398A), trained on the
older source ligands. Repeated publisher/preprint retrieval attempts and author
archive checks did not recover a trustworthy complete structure mapping.
Some numerical values were exposed during retrieval and are logged. Older/newer
conditions also differ. No external prediction/scoring was performed, and no
better-looking retrospective result replaced the primary task.

| Hypothesis | Classification | Evidence and scope |
|---|---|---|
| H1: conformer awareness improves selectivity prediction | **Promising but statistically inconclusive** retrospectively; registered external comparison not evaluable | Lower RMSE on two small selectivity datasets; weak equal-dimensional control, four families and adverse yield evidence prevent generalization |
| H2: quantum populations improve on force-field weights | **Unsupported** in the tested subset | Unfavorable matched-geometry point estimate, wide interval and six ligands/three families |
| H3: certified regional descriptors add predictive information | **Unsupported** in this panel | No consistent improvement; large extrapolation failures and sensitivity to numerical perturbations |
| H4: radius profiles add relevant information | **Promising but statistically inconclusive** | Suzuki improvement; small/mixed changes elsewhere, capacity and external-validation limitations |
| H5: predictive usefulness transfers to independent external data | **Not evaluable with available data** | External structure/response admission failed; grouped retrospective splits do not replace an external experiment |

Failure to meet support criteria does not establish absence of a chemical
relationship. Predictive associations do not establish mechanism or causation.

## 8. Computational cost

[PERFORMANCE.md](PERFORMANCE.md) separates ingestion, identity checks, conformer
generation, quantum calculation, native descriptors, feature reduction and model
fitting. The main 1,432-conformer certified native pass took 718.65 s wall and
2,006.88 s child CPU time; 92 models took 32.07 s wall. This expensive certified
workload differs substantially from finite-grid kernels.

Allocation instrumentation and one/three-thread diagnostic runs preserve
identical descriptor results, but ordinary concurrent workstation load prevents
a controlled speedup claim. The historical 107.49×/117.47× Morfeus comparisons
and 34,296.4 files/s remain historical, workload-specific results. This campaign
does not establish a new whole-quantum-workflow speedup. Network retrieval,
manual source/identity review, conformer searches and electronic structure are
outside any descriptor-kernel acceleration claim.

## 9. Reproducibility and limits

[REPRODUCIBILITY.md](REPRODUCIBILITY.md) provides frozen inputs, hashes, source
versions, environment specifications, commands, archive verification and raw
evidence locations. All seeds are recorded. Original/derived geometries, actual
energies, rejected conformers, failed controllers, partial model runs, predictions
and source-retrieval failures remain available. Accepted improvements are in
separate Git commits; no release or publication was made.

The historical **128,021 observations across 13 lanes reproduce exactly**.
The complete new native/feature/model replay also passes, and a separately restored
checkout reproduces all final feature tables and statistical predictions.
Rust tests pass on the current toolchain and Rust 1.85 after restoring unchanged
runtime fixtures to the isolated source copy. Binding, research-pipeline,
continuous-volume, regional, radius, thermodynamic and leakage tests are included.
Morfeus/DBSTEP/Kraken references were rerun with their actual residuals and
explicit error cases retained; agreement with historical outputs is not a claim
that different scientific conventions are identical.

The main remaining limits are experimental error and source-table discrepancies;
partially verified stereochemistry; uncertain free/complex geometry; incomplete
conformer coverage and energy models; few independent families; model
instability and extrapolation; failed external-data admission; and incomplete
cross-platform reproduction. The evidence supports using StericX as a tested
research descriptor engine with careful validation. It does not support treating
its descriptors alone as generally reliable predictors of catalytic outcomes.
