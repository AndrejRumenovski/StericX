# Predictive reliability and statistical evidence

The primary analysis is the frozen nested ridge experiment on 390 matched
published observations, 16 phosphines and three ligand subclasses. Every panel
uses identical observations, outer folds and a common published substrate
oxidative-addition covariate. Outcomes are ln reported rate, not kcal/mol.
Repeated substrate measurements do not create 390 independent ligand identities.
No coordinated Ni response model was fitted because no trustworthy matched
experimental endpoint was acquired.

## Protocol and capacity

Outer holdouts are neither-Cy-nor-Ad, cyclohexyl-containing and adamantyl-containing
ligands. The frozen key `acyclic` means the first operational group, including
benzyl substituents; it is not a literal assertion of an entirely acyclic graph.
Within each outer training set, leave-family-out macro-MAE selects ridge alpha
from [0.01,0.1,1,10,100,1000]. Scaling is refitted inside each training split.
The final outer model refits on its training data only. B/C use four molecular
features (L/B1/B5/%Vbur), D uses three (HOMO/LUMO/donor GFN2 charge), E/F use seven.
B3 uses L/B1/%Vbur as a prespecified equal-dimension control. The common substrate
covariate is additional to these counts. Gap is not added because it is exactly
redundant with HOMO and LUMO. D/E/F all use the same new GFN2 method and charge
scheme; no DFT/xTB mixture is passed off as one panel.

OLS, elastic net, two-component PLS, Huber and fixed-kernel GPR use the same outer
partitions and finite protocol-defined tuning budgets. No model is relabeled
primary because it performed well. Raw predictions, residuals, all tuning scores,
scalers, rank, singular values, leverage and domains are retained. The independent
audit verified disjoint observations/ligands/families as applicable and training
means for 953 recorded fits. Ligand identity never crosses a ligand/family outer
split; substrate holdouts deliberately allow ligand reuse and are labeled as such.

## Primary results

| Panel | MAE | RMSE | Numerical-domain coverage | MAE on accepted observations |
|---|---:|---:|---:|---:|
| A training mean | 1.5967 | 1.9908 | 100% | 1.5967 |
| A substrate covariate | 1.4233 | 1.7529 | 100% | 1.4233 |
| A training substrate mean | 1.3852 | 1.7068 | 100% | 1.3852 |
| B free steric | 1.5174 | 1.7695 | 46.15% | 1.3447 |
| B3 free steric, three features | 1.1927 | 1.5769 | 51.28% | 0.9978 |
| C PdL steric | 1.2154 | 1.5444 | 38.46% | 1.0496 |
| C PdL2 steric | 1.0703 | 1.3827 | 38.46% | 1.2241 |
| D free electronic | 0.5726 | 0.7117 | 51.28% | 0.5888 |
| D PdL electronic | 0.8484 | 1.0236 | 41.03% | 0.6361 |
| D PdL2 electronic | 1.0441 | 1.2996 | 41.03% | 0.7813 |
| E free combined | 1.3450 | 1.6197 | 33.33% | See machine table |
| F PdL combined | 1.1398 | 1.4228 | 33.33% | See machine table |
| F PdL2 combined | 1.0574 | 1.3262 | 20.51% | See machine table |

Full R², bias, residuals, family breakdowns and every estimator/split appear in
[model_metrics.csv](results/model_metrics.csv) and [models.json](results/models.json).
D-free has R²=0.8526; B-free has R²=0.0889. These are held-subclass associations
in this specific series, not established general catalytic prediction accuracy.

The paired family-resampling RMSE difference C-PdL2 minus B-free is −0.3867
(descriptive 95% interval −0.9822 to +0.1239); F-PdL2 minus B-free is −0.4433
(−1.0919 to +0.0309). With only three groups, these intervals cannot establish a
general coordination advantage. D-free versus equal-capacity B3 improves by
−0.8652 (−1.1641 to −0.4971), but adding sterics back to D-free worsens RMSE by
0.9080. More physically motivated inputs are not automatically a better model.
Intervals resample fixed cross-fitted predictions, without full model refitting
or multiplicity correction; they are not calibrated prediction intervals.

## Stability and alternate partitions

Standardized training design condition numbers range 1.68–3.28 for B-free,
1.41–1.85 for D-free, 10.61–23.31 for E-free and 12.03–16.71 for F-PdL2.
The new combined panels increase collinearity and capacity relative to a small
number of unique training ligands. They do not reproduce the historical extremes,
but regularization does not guarantee transfer. Ridge leverage is calculated
from the actual fitted design and kept distinct from the generic domain proxy.

| Split | B-free RMSE | C-PdL2 | D-free | E-free | F-PdL2 |
|---|---:|---:|---:|---:|---:|
| Leave ligand out | 1.1880 | 1.1334 | 0.7280 | 0.8532 | 1.4339 |
| Leave branching group out | 1.1651 | 1.1571 | 0.7334 | 0.8559 | 1.4387 |
| Leave Murcko scaffold out, nine groups | 1.1812 | 1.1369 | 0.6994 | 0.9831 | 1.4321 |
| Leave substrate out; ligands reused | 0.9096 | 0.8824 | 0.6491 | 0.6796 | 0.8009 |
| Published source1→source2, 70 rows | 0.9978 | 0.8548 | 0.8416 | 0.9030 | 0.8454 |
| Original-verified source1, 319 rows | 1.7883 | 1.7124 | 0.6385 | 1.4925 | 1.3725 |

The source1→2 observations were previously published and exposed; this is not a
blinded external test. Original-verified results exclude one conflicting rate
cell and all unverified original set2 cells. The 389-row conflict-excluded results
are also preserved. The source1 result weakens the simple coordinated-sterics
improvement while retaining the limited electronic association.

For primary B/D/F-PdL2 respectively, RMSE is 1.647/0.712/1.781 (OLS),
1.680/0.711/1.421 (elastic net), 1.683/0.807/1.178 (PLS),
1.743/0.708/1.771 (Huber), and 1.873/1.524/1.830 (GPR).
The favorable PLS F result remains secondary. Nonlinearity does not improve this
small dataset reliably. Across-estimator disagreement correlates with absolute
ridge residual only modestly (Spearman 0.384 B, 0.067 D, 0.202 F); no outer-error
threshold was fitted and repeated-ligand p-values are not used for inference.

An additional explicitly secondary Murcko holdout uses nine graph-defined groups,
the same 390 observations/panels, unchanged inner family tuning and training-only
transformations. Its fold registry is frozen before its fits and verifies zero
ligand overlap in each outer split. It adds 5,070 preserved predictions. Many
acyclic phosphines share the empty scaffold and several groups are singletons;
these results are not a universal family-transfer test. Morgan similarity remains
a separate diagnostic. Reaction-family transfer is not evaluable
from this single-reaction dataset; historical reaction datasets retain separate
responses, units and models.

## Applicability domain and abstention

The native domain deduplicates training ligand identities, requiring consistent
features/family on repeats. z=(x−μtrain)/σtrain uses population SD, with constant
columns assigned scale 1. Nearest-neighbor distance is min||z−zi||2. Its threshold
is the 95th percentile of leave-other-identity-out training nearest distances.
Mahalanobis distance is sqrt(zᵀ[(0.9)S+0.1I]⁻¹z), where S is the sample covariance
of standardized unique training ligands; its threshold is the 95th percentile
of training radii. Range violations and family novelty are explicit. Thresholds
never use held-out errors. The regularized leverage proxy 1/n+d²/(n−1) is not
misrepresented as exact OLS leverage.

The numerical union policy abstains on any range, nearest-distance or
Mahalanobis warning. It always retains the raw prediction and all warnings.
Coverage in the table is numerical coverage only. Every outer family is novel;
requiring prior family membership therefore gives **zero coverage**. Numerical
proximity must not be relabeled demonstrated chemical support.

Abstention does not universally lower MAE: C-PdL2 and D-free have worse accepted
MAE than full MAE. The warnings detect unsupported geometry of feature space,
not a calibrated error probability. Coverage and rejected-case errors are in
[domains.json](results/domains.json). No clipping conceals extrapolation.

On the historical 137 observations, the 102.8457 kcal/mol and −111.2393% raw
predictions are both flagged by the new training-only domain. Across the stored
historical panels, accepted-only errors often improve at 25–67.5% coverage;
this is retrospective usefulness, not a promise that future large errors are
always detected. All 411 historical panel predictions remain unchanged.

For bounded PHOSS responses, a secondary regularized fractional-logit mean uses
the actual y∈[0,1] with quasi-Bernoulli log loss, no invented binomial trial counts,
and no endpoint pseudocounts. Predictions are bounded by the model, not clipped.
PHOSS-C MAE/RMSE is 22.47/29.15 percentage points; PHOSS-D is 6.63/21.40, with
R²=−0.105 for D. This is a boundedness improvement, not established general
accuracy superiority; its tuning objective differs from historical ridge.

## Ensembles

The exploratory ensemble comparison uses the exact intersection of 370
observations/15 ligands, with all single-state controls refitted there. Generated
first-state combined RMSE is 1.1713; minimum-electronic-energy state 1.3751;
electronic-weighted mean 1.3740; unweighted mean **5.5808** (R²=−8.324).
Weighted minus first-state ΔRMSE=+0.2027 with interval −0.1570 to +0.7757.
Weighted minus minimum-energy-state ΔRMSE=−0.00117, interval −0.00881 to +0.00158.
These incomplete gas-phase ensembles provide no reliable averaging advantage.
No failed model or unfavorable family was removed from the report.
