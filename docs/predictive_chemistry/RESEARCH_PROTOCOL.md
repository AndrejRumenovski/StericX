# Locked predictive chemistry protocol, version 1

This protocol is written before retrieving numerical outcomes from the new
Suzuki–Miyaura/PHOSS supplementary tables. Source abstracts and qualitative
conclusions have been read, including a reported outlier and published prediction
quality in DOI 10.1039/D3OB00398A. This is literature-informed external validation,
not a claim of complete blindness to the publication. No numerical per-ligand
response, feature selection or new model evaluation has been inspected here.
Cadge Ni-hDA, the earlier cross-coupling studies, and the 63/42-row bisphosphine
matrices have historical outcome exposure and are retrospective only.

## Primary comparison

Primary task: ligand-controlled C–Cl versus C–O Suzuki–Miyaura chemoselectivity,
DOI 10.1039/D3OB00398A and its original Sigman/Gensch screening source. Development
rows are the earlier L1–L32 records. The newly measured L33–L62 records are the
one-shot external set. Any duplicated molecular identity across those partitions
is removed from the external novelty analysis and reported separately. This split
is by source experiment, not by measured selectivity. If original ratios,
conditions or reliable structures cannot be recovered, mark the primary comparison
not evaluable; do not substitute an attractive alternative as primary.

Primary response: signed apparent ΔΔG = RT ln(product 2/product 3), kcal/mol, with
the original temperature and product convention. This is a kinetic selectivity
proxy, not a measured activation barrier. Primary metric: RMSE. If temperature
cannot be verified, use log-ratio only as a separately labeled secondary endpoint.
Unquantified/zero/censored ratios are excluded from ordinary regression with
reasons and retained as censoring records. No epsilon or invented yield is added.
Values at reported detection bounds remain bounds. Rounding intervals are retained.
Yield, ee, regioselectivity, rate and energy endpoints never share a pooled target.

Primary hypothesis H1: ensemble-aware conventional descriptors lower external
RMSE relative to single-conformer descriptors at equal model family/tuning budget.
Both use ridge with alpha in [0.01,0.1,1,10,100,1000], chosen by grouped inner CV.
Single state is the first source conformer ID; generated lane uses the first
accepted embedding. Neither is called lowest energy without energy evidence.
Conventional features are L/B1/B5, total %Vbur and pyramidalization. Ensemble panel
uses minimum/maximum/mean/SD/range for these quantities; ridge capacity and unequal
feature counts are disclosed, with a same-dimension mean-only comparison.

Primary statistical comparison: paired external squared errors, cluster bootstrap
by ligand structural family (10,000 replicates, seed 20261129), reporting ΔRMSE and
its descriptive 95% interval; exact family sign-flip when feasible. Support requires
negative ΔRMSE with interval wholly below zero, no reversal against the mean-only
capacity control, and at least eight independent external families. Otherwise a
beneficial point estimate is promising but inconclusive. Few clusters, publication
exposure and chemical domain shift limit inference even when a criterion passes.

## Outcome-independent structure and feature rules

Match source graph, formal charge, protonation, P donor and mapped stereo. Preserve
all unresolved structures but exclude conflicts from the verified primary lane.
Use original conformers when source mapping exists. For a separate generated lane:
ETKDGv3 seed 20261129, 20 attempts/ligand, one thread, enforced encoded chirality;
MMFF94 up to 2000 iterations, 0.25 Å symmetry-aware heavy-atom RMS pruning before
and after optimization. Retain failures and pre/post structures. Do not use a
response to select a conformer, energy method, descriptor, radius or exclusion.

Kraken monophosphine convention: virtual metal 2.28 Å opposite the P-neighbor unit
vector sum, R=3.5 Å, radius scale 1.17, H excluded from volume and included in
Sterimol. All three neighbor-defined frames are retained. Orientation-independent
regional summaries use extrema and adjacent-quadrant differences; raw oriented
bins require documented atom/frame correspondence. Rust supplies every geometric
descriptor and certified integral. No Python replacement of the scientific engine.

Regional features: continuous quadrant/octant extrema, adjacent-quadrant maximum
difference, and SD of octant occupied fractions. Radius profile: R=[3.0,3.5,4.0,4.5]
Å, occupied volumes and incremental shell occupancy fractions. These describe
directional and radial crowding, not mechanism. Certified tolerance 0.05 Å³;
0.005 Å³ on a deterministic subset (first accepted state of the three smallest
eligible structures by heavy-atom count, ID as tie-break). Keep target failures.
No outcome-guided relaxation of numerical budgets.

## Secondary models and hypotheses

A: training mean and available experimental condition predictors. B: conventional
single state. C: conventional ensemble. D: B/C plus certified regional summaries.
E: B/C plus radial summaries. F: quantum-weighted features on the matched eligible
subset. G: steric plus source electronic descriptors when source provenance and
non-outcome-selected columns are established. Compare G to electronics alone.
All comparisons use identical eligible observations; report sample loss.

Ridge is primary. OLS, lasso, elastic net, PLS (at most two components), fixed
random forest (300 trees, min leaf=3), fixed gradient boosting (100 trees,
depth=2, learning rate=.03) are secondary. No neural networks. GPR only if a
specific physical kernel and sufficient training data justify it; otherwise
document omission. All scaling, imputation, selection and tuning are training-only.
Use leave-family-out outer CV and grouped inner tuning. Families are assigned
from connectivity before outcomes (P first-shell elemental composition plus
alkyl/aryl donor substitution classes; subdivided scaffold grouping reported).
Conformers and repeated measurements of a ligand always share partitions.

H2 compares F to MMFF weighting at matched geometries/membership; gas-phase
electronic energies never become claimed solution free energies. H3 compares
regional-added to conventional models; H4 compares radial-added to conventional;
H5 requires usefulness relative to the training mean on the external source set.
H2–H5 are secondary, with uncertainty and multiple-comparison caveats. Each will
be supported within scope, promising but inconclusive, unsupported, contradicted,
or not evaluable. Absence of significance is not proof of no chemical effect.

## Quantum subset and limits

Historical 401/1058/2063 are identity diagnostics, not silently repaired training
data. Representative new quantum subset: the three smallest and three largest
eligible development ligands by heavy-atom count, ID tie-break, selected without
outcomes. At most five MMFF states per ligand, chosen by distinct geometry then
MMFF energy, are optimized with installed GFN2-xTB, neutral charge/spin when
verified, gas phase, tight optimization, 15-minute cap per state. Compare matched
published, ETKDG/MMFF and optimized xTB states. Check connectivity and stereo
again; collapse duplicates before weights, degeneracy one with limitations.

Solvent and energy sensitivity: available xTB ALPB solvent matching source if
supported; otherwise clearly named proxy sensitivity only. T=298.15 K and reaction
temperature; ±0.5 and ±1 kcal/mol random relative-energy perturbations, seed
20261129. Higher-level DFT: two smallest selected ligands, up to two states each,
PBE/def2-SVP single points on xTB geometries if a free local engine can be installed;
one-hour cap/state. Record SCF convergence. This is refinement, not DFT optimization
or free energy. No imaginary-mode-free minimum claim without a Hessian.

## Reporting and one-shot test

Freeze source hashes, row identity, feature definitions, group assignments and
model configurations before external scoring. Save external predictions before
joining external outcomes, then evaluate once. Any implementation defect warrants
a versioned correction with both results preserved; it does not restore blindness.
Report MAE, RMSE, R², bias, Pearson/Spearman, residuals, family performance,
extrapolation and cluster uncertainty. Prediction intervals only with explicit
coverage assumptions. Preserve all fits, failures, rejected geometries and logs.
Ordinary-load timings describe stage cost, not a competitive speedup.
