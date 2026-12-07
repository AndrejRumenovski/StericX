# StericX coordination, electronics and predictive chemistry

Scientific campaign: 30 November 2026; controlled timing and final closure: 7 December 2026.
Original engine: `16066f69999bbafdf56ec53f7de2f134b4bdfb4b`.

**Status:** Complete within the documented feasible scope, including implementation,
scientific evaluation, regression and fresh controlled timing. Independent external
predictive transfer remains unestablished; completion does not imply every
hypothesis was supported. [Requirement audit](COMPLETION_AUDIT.md).

StericX now supports explicit metal-centered geometry, validated external
electronic results, integrated features, compatible conformer ensembles and
training-only applicability-domain warnings through Rust and Python. The
historical engine's **128,021 scientific outputs remain exactly unchanged**.
The accepted performance change removes temporary bond-order parsing allocations;
the validated numerical kernels and existing free-ligand defaults remain intact.

The chemical conclusion is narrower than the engineering result. In the new
matched Sonogashira dataset, a small **free-ligand electronic panel** predicts
held-out ligand subclasses better than the tested steric and combined panels.
Coordinated sterics improve several point estimates, but small-family uncertainty,
source-method ambiguity and secondary-contact sensitivity prevent a general
claim of superiority. More descriptors and approximate ensemble weighting do
not consistently improve prediction. No trustworthy, genuinely untouched
external experimental test was obtained.

![Campaign evidence](figures/campaign_evidence.png)

Panels A/C use 390 observations and 16 ligands; panel B uses a separately matched
370-observation, 15-ligand intersection. Their scores are not directly equivalent
experiments. Panel D's error bars bound integration for specified atom spheres,
not uncertainty in chemistry, geometry, method or experimental response.

## 1. Coordination chemistry and structures

The campaign acquires and verifies 51 published computational structures
(17 free phosphines, 17 PdL, 17 PdL2) and three experimental Ni(dppe)Cl2 CIF
structures. Organic graph isomorphism, atom maps, donor indices and encoded
stereochemistry establish identities. File order is not a ligand mapping.
P(sBu)3 has incompatible unspecified stereoisomer assignments and is excluded
from the primary matched comparison. The remaining sixteen identities pass
their encoded checks; missing stereochemical information is not thereby resolved.

New Pd models explicitly assume neutral Pd(0), d10 singlets. The bare PdL/PdL2
structures are specified representations, not experimentally established active
catalysts. Ni(dppe)Cl2 contains Ni(II), d8, chelating dppe and two chlorides;
its deposited geometry is slightly distorted square planar. Singlet/triplet
computations test explicit hypotheses, not spin measurements from diffraction.
No Ni catalytic response was verified, so Ni results are not added to predictive
scoring. [Coordination justification](COORDINATION_CHEMISTRY.md),
[complete structure registry](STRUCTURE_REGISTRY.md).

The source Lu supplement prints an unresolved optimization basis name,
`def-TVZPD`, alongside B3LYP and Pd LANL2DZ. Its geometry solvent, dispersion
and original electronic-state inputs were not independently recovered. Those
gaps remain visible rather than being replaced with plausible settings.
The Ni source's unusual ligand C–C bond, calculated riding H positions and
crystal packing also limit isolated-molecule interpretation.

For sixteen matched identities, published free→PdL differences average
0.164 Å in L, 0.129 Å in B1, 0.070 Å in B5 and 3.549 percentage points in
buried volume. Free→PdL2 L1-only differences average 0.205/0.150/0.069 Å
and 0.910 pp. Metal–P distances and axis conventions also differ; these are
representation differences, not isolated causal coordination effects. A
secondary fixed-virtual-center control changes the predictive results, confirming
that frame choice matters. [Free/coordinated comparisons](FREE_VS_COORDINATED.md).

Experimental Ni C150 gives 53.7807% dppe-only occupancy, 32.9593% chloride-only,
and 80.8849% for their nonmetal union. Overlapping volumes are counted once.
The central Ni never contributes to ligand occupancy. Both P axes, bite angles,
regional volumes and radius profiles were evaluated. Extracted bound dppe is
not misrepresented as an independently measured free ligand.

## 2. Quantum chemistry

External xTB and PySCF perform the electronic calculations. Rust validates and
extracts the results. All 51 GFN2 source-geometry single points and 62 new
optimizations converge across the source-seeded, generated-state, Ni/dppe and
ALPB-THF lanes. Convergence does not imply admission or a vibrational minimum.
The generated PdL lane admits 40/48 states after graph, stereochemical and
additional-contact checks. Isolated-dppe relaxation is excluded for an unresolved
distance-inferred P–P connectivity change. All exclusions remain preserved.

The prospective higher-level subset uses PBE-D3(BJ)/def2-SVP for free/Pd-bound
P(iPr)3 and PBE/TPSSh vertical singlet/triplet calculations on the Ni crystal.
Pd has an explicit 28-electron-core def2 ECP; Ni is all-electron. Per-job settings,
convergence, energies, spin expectations, cost and failures are reported in
[QUANTUM_GEOMETRY_STUDY.md](QUANTUM_GEOMETRY_STUDY.md). Both Ni singlet methods converge at the same crystal geometry; their orbital
gaps differ by 1.27034 eV, demonstrating substantial method dependence. These
calculations do not establish an active species, an electronic ground state or
a solution free-energy ordering.

The Pd optimization times out at its original 1,800 s limit; its failed
trajectory is retained and excluded from optimized-geometry comparisons.
Both Ni triplet SCFs also time out without convergence; no singlet–triplet
gap or ground-state assignment is reported. A separately labeled PBE single
point on the original published PdL geometry converges. It is not substituted for a successful geometry refinement.

Free P(iPr)3 DFT geometry optimization converges, but its initial finite-field
polarizability tensor fails validation despite converged field SCFs. A locked
tighter-SCF/grid calculation passes the same tolerance without symmetrizing
the tensor. It gives αiso=19.13778 Å³ and dipole=1.16703 D. The initial failed
response and independent reference-formula failures are retained. No basis or
field-size convergence claim is made. Sparse Cartesian ESP samples and the
small DFT subset are excluded from the uniformly available predictive panels.

## 3. Descriptor implementation and independent validation

The separate `coordination` API requires explicit metal identity, charge,
multiplicity, donor mapping, ligand partition, frame, origin and provenance.
It supports monodentate/multidentate ligands, multiple coordinated ligands,
ancillary selections and explicit inclusion/exclusion. Existing free-ligand APIs
keep their original conventions, including library/CLI center-distance differences.

Electronic modules validate native xTB 6.4 output and a versioned PySCF export.
They preserve raw units, named charge/bond-order schemes, atomic correspondence,
ECP electron counts, method/basis/solvent, convergence and exact geometry hashes.
Integer and fractional occupations, unrestricted alpha/beta channels, missing
properties and malformed/failed outputs are handled explicitly. Orbital gaps are
not relabeled excitation energies; orbital eigenvalues are not invented ΔSCF
ionization energies or affinities.

Integrated feature rows have deterministic order, units, source and optional
numerical bounds. They include total/quadrant/octant volume, accessibility,
radius profiles, raw Sterimol, donor geometry and calculated electronic features.
Compatible ensembles provide complete-case min/max/mean/SD/range and explicitly
labeled electronic-energy weighted means. Different species or electronic
methods cannot silently share weights. [Mathematical definitions](ELECTRONIC_METHODOLOGY.md),
[API usage](API_USAGE.md).

Independent checks include 4,126 comparisons across sixty source-seeded GFN2
results, analytical conversion/occupation/tensor fixtures and real unrestricted
OH and water outputs. Eighty matched geometric comparisons have Morfeus volume
mean/max differences 0.01641/0.04601 pp. Selected-ligand L agrees with Morfeus
and DBSTEP within 4.75×10⁻⁷ Å. Sampled B1 and all-ligand directional-L definition
differences are retained and explained, not hidden by changing kernels.
All 44 refined total/regional certificates and 132 radius integrations reach
their stated targets. [Validation details](ELECTRONIC_VALIDATION.md).

The final stable Rust and MSRV 1.85 suites each pass **399 default-feature
tests and 403 all-feature tests**, including profiling/allocator checks. The
rebuilt and locally wheel-installed Python binding passes **74 tests**. Strict Clippy, formatting and Apple ARM /
Windows x86-64 compile checks pass. Those are not runtime cross-platform tests.
Correctly configured Valgrind reports zero memory errors on the new workload.
Fresh Kraken/reference runs retain eight topology disagreements and existing
definition-dependent residuals. Their runner's broad `scientific_pass=false`
is preserved; successful execution and exact historical replay are not universal
physical validation. Miri and fresh ARM runtime tests were unavailable.

## 4. Predictive evaluation and experimental verification

The frozen primary panel contains **390 observations, 16 ligands and three narrow
structural subclasses**. All representation comparisons use the same observations,
outer folds, training-only scaling and nested ridge search. Each panel shares
the independently published substrate oxidative-addition covariate. A fixed
three-feature steric panel provides an equal-capacity electronic comparison.
Repeated reaction observations are not treated as hundreds of independent ligands.
[Frozen protocol](EXPERIMENTAL_PROTOCOL.md), [amendments](PROTOCOL_AMENDMENTS.md).

| Primary nested ridge panel | Molecular features | MAE | RMSE |
|---|---:|---:|---:|
| Experimental substrate covariate | 0 | 1.4233 | 1.7529 |
| Training substrate-specific mean | 0 | 1.3852 | 1.7068 |
| B: free steric | 4 | 1.5174 | 1.7695 |
| B3: fixed free steric control | 3 | 1.1927 | 1.5769 |
| C: PdL steric | 4 | 1.2154 | 1.5444 |
| C: PdL2 steric | 4 | 1.0703 | 1.3827 |
| D: free electronic | 3 | 0.5726 | 0.7117 |
| D: PdL electronic | 3 | 0.8484 | 1.0236 |
| D: PdL2 electronic | 3 | 1.0441 | 1.2996 |
| E: free combined | 7 | 1.3450 | 1.6197 |
| F: PdL combined | 7 | 1.1398 | 1.4228 |
| F: PdL2 combined | 7 | 1.0574 | 1.3262 |

Errors are in **ln of the reported rate scale**; no unverified caption unit
conversion is applied. R², bias, family errors, every residual and raw prediction
are supplied in the results and compressed evidence. Free electronic R² is
0.8526, versus 0.0889 for the four-feature free steric panel.

Paired fixed-prediction, family-bootstrap ΔRMSE for PdL2 sterics versus free
sterics is −0.3867, with 95% interval [−0.9822,+0.1239]. PdL2 combined versus
free sterics is −0.4433 [−1.0919,+0.0309]. Three families give weak, coarse
uncertainty estimates. Electronic versus equal-capacity B3 is −0.8652
[−1.1641,−0.4971], a strong association within this selected series, not
mechanistic causation or external validation. Combined free descriptors are
substantially worse than electronics alone. Many panels and secondary analyses
are reported without a familywise multiplicity correction; these intervals are
not a collection of independent confirmatory significance tests.

OLS, elastic net, PLS, robust Huber and a fixed-capacity Gaussian process were
also evaluated; no large neural model was introduced. Ligand, branching,
Murcko-scaffold, substrate and already-exposed published-source transfer sensitivities are
reported separately. Higher-dimensional combined panels have larger condition
numbers and unstable extrapolation. No best secondary score is relabeled primary.
[Full model reliability report](MODEL_RELIABILITY.md).

The secondary nine-scaffold holdout has RMSE 1.1812/1.1369/0.6994/0.9831/1.4321
for free steric/PdL2 steric/free electronic/free combined/PdL2 combined panels.
Its 5,070 predictions preserve the same feature/tuning rules and have no outer
ligand overlap. Empty acyclic scaffolds and singleton groups limit interpretation.
The primary family key `acyclic` is an operational neither-Cy-nor-Ad group that
also includes benzyl substituents; the report clarifies the name without changing
the frozen assignments or predictions.

The exploratory ensemble comparison refits all controls on 370 observations.
RMSE is 1.1713 for the first admitted generated state, 1.3752 for minimum energy,
1.3740 for approximate electronic weighting, and **5.5808 for the unweighted
mean**. Weighted-minus-first ΔRMSE is +0.2027 [−0.1570,+0.7757]. Sparse three-start
ensembles and electronic energies do not establish equilibrium populations.

Original experimental verification recovered the 2008 publisher supplement and
checked all 340 source-set-1 cells: 339 agree with the later workbook; one is
3.853 versus 3.833. The frozen 390-row primary result remains intact. Separate
389-row conflict-excluded and 319-row original-verified analyses preserve the
discrepancy and show similar strength for free electronics. The source-set-2
original numerical supplement was not recovered. Matsuoka external data were
revisited through multiple primary routes but a complete trustworthy
structure-to-response mapping remained unavailable. No guessed external score
is reported. [Source verification and access failures](STRUCTURE_REGISTRY.md).

## 5. Reliability and applicability domains

Rust domains use unique training ligand identities, standardized nearest-neighbor
distance, regularized Mahalanobis distance and descriptor ranges. Thresholds and
transformations are fit only on training data. Family novelty is a distinct
warning; modeling also records leverage, scaffold/fingerprint similarity and
model disagreement. Raw predictions remain available when the model abstains.

Both historical extreme predictions—102.845671 kcal/mol selectivity and
−111.239312% assay response—are flagged without clipping or rewriting them.
On the new primary panel, numerical-domain coverage is 20.5–51.3% for the
displayed combined/electronic/steric models. Every held-out structural subclass
is novel, so requiring a previously observed family gives **zero coverage**.
Numerical acceptance must not be described as established chemical support.

Abstention is not uniformly helpful: accepted PdL2-steric MAE is 1.2241 versus
1.0703 overall; free-electronic accepted MAE is 0.5888 versus 0.5726 overall.
Other panels improve at reduced coverage. Coverage, errors and abstentions are
reported together. No calibrated probability of failure or prediction interval
is claimed. A separate fractional-logit sensitivity models bounded assay means
without arbitrary clipping, endpoint pseudocounts or invented trial counts.

## 6. Computational performance

The workflow is profiled from parsing/preparation through quantum calculations,
native extraction, Python transport and statistical fits. The isolated WBO
optimization saves 30/110 allocations and 1,920/7,040 requested bytes per
free/metal parse. Scientific outputs remain exact. Callgrind flamegraphs and
allocation counters are retained; unavailable hardware counters are not replaced
with invented cycles or IPC. Complete timing scopes, thread scaling, memory,
fresh benchmark receipts and limitations are in
[PROFILING_REPORT.md](PROFILING_REPORT.md).

Source single points take 8.60 s for 51 GFN2 jobs and nine source optimizations
take 51.27 s. The free DFT geometry/initial response alone takes 1,467 s and its
response refinement another 828 s under ordinary activity. Native parsing and
descriptor throughput measure different work. Python transport is material for
small batches; increasing threads does not always improve performance. No
validated geometric kernel was rewritten to chase a benchmark number.

The preserved November ordinary-load diagnostics include 504 executions. The six-thread
legacy workload measures 32,908.6 files/s; original/final timing intervals include
no change. Electronic parsing measures 59,975/18,624 requests/s for free/metal
fixtures, with no clear timing gain from the allocation optimization. Quiet
pre/post gates fail, so those measurements are not controlled speed claims.

A completion-audit addendum adds 108 fresh common-grid comparisons against
Morfeus and the DBSTEP occupancy-kernel workflow. All outputs match their
admitted references; warmed diagnostic time ratios are about 99–108× on this
specific twelve-conformer, three-radius task. Both quiet endpoints fail, so no
controlled or default-workflow speed claim follows from those diagnostics.

On 7 December, explicit user authorization enabled **612 additional controlled
executions**: 504 native/original comparisons and 108 external comparisons. Both
suites pass the unchanged pre/post host gates and all scientific output checks.
The 10,000-calculation legacy workload measures **34,106.1 files/s on six threads**,
versus 33,835.0 for the frozen original in the same run. Their original/final time
ratio is 1.0080 with descriptive paired 95% interval [0.9803,1.0283]; no clear
speed change is established. Historical 34,296.4 files/s remains a separate result.

Warmed native electronic extraction reaches 62,196.7/19,175.3 requests/s and
combined extraction 6,548.8/3,045.7 for free/metal fixtures. Parser intervals still
include no change; the optimization's demonstrated benefit is reduced allocations.
In the fixed twelve-conformer, three-radius comparison, warmed Morfeus/Rust
time ratios are 101.77×/110.67× at one/six workers, and DBSTEP-kernel/Rust ratios
are 95.30×/99.99×. These are matched workflow ratios, not a DBSTEP default-API,
DFT-runtime or universal speed comparison. Full timings, dispersion, resource
scopes and unfavorable control shifts are retained in the profiling report.

The user authorized temporarily pausing Warp and unnecessary processes. A
bounded watchdog paused only the Warp GUI and two Discord GUI processes;
terminal command runners and system services continued. All three exact process
identities were resumed and independently checked after timing. The initial
I/O-readiness failure is retained; no gate or trial was removed to improve results.

## 7. Hypothesis assessment

| Hypothesis | Classification | Evidence and boundary |
|---|---|---|
| H1 Coordination relevance | Promising but statistically inconclusive | Coordinated steric point estimates improve; three-family uncertainty crosses zero and frame controls matter |
| H2 Electronic relevance | Supported within the tested scope | Small free-electronic panel beats equal-capacity sterics in this selected series; incremental combined-feature benefit is metric/model dependent, with no independent transfer claim |
| H3 Combined representation | Promising but statistically inconclusive | Combined coordinated panel improves over conventional free sterics, but uncertainty crosses zero and electronics alone is better |
| H4 Ensemble relevance | Unsupported | Tested incomplete ensembles/approximate weights do not improve reliably; unweighted means can fail badly; rigorous thermodynamic ensembles remain untested |
| H5 Model reliability | Supported within the retrospective tested scope | Flags both historical extremes and exposes novelty; error improvement depends on panel and coverage, without calibrated guarantees |
| H6 External transfer | Not evaluable | No genuinely untouched external dataset with verified mappings was obtained |

## 8. Reproducibility and remaining limitations

[REPRODUCIBILITY.md](REPRODUCIBILITY.md) records commits, source/dataset hashes,
environments, commands, raw archives, restoration checks and the distinction
between exact replay and numerical portability. Molecular XYZ/CIF sources,
quantum inputs/outputs, model folds, raw predictions and failed experiments are
retained. The original portable bundle has 3,153 verified files; 85 archived feature
requests replay exactly, including the rejected response. Separate commits
isolate accepted implementation and performance work. Additional immutable
bundles preserve the external comparison and final controlled trials; all earlier
archives were verified unchanged. The final source seal and archive manifests
identify the exact contents. No release, package publication, GUI development
or unrelated user-file change is included.

The largest remaining limitations are chemical representation and independent
data, not merely grid precision: unresolved source methods/stereochemistry,
unverified catalytic species, missing explicit reaction partners/solvent,
incomplete conformer and spin searches, no vibrational minima or solution free
energies, small electronic-method coverage, sparse/coordinate-dependent ESP,
method-dependent charges, three narrow validation subclasses, a source response
conflict, and no untouched external experiment. Numerical certificates and
extraction tests cannot remove these limitations. The engineering extension is
validated within its declared contracts; general predictive superiority is
**not established**.
