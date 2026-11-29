# Predictive results

The registered independent external comparison is **not evaluable**. The results
below are retrospective grouped predictions on four separately modeled endpoints.
They provide qualified evidence that the descriptors can be useful in some tasks,
but do not establish independent external predictive superiority.

## Scope and validation

The final admitted set has **137 ligand–reaction observations, 74 unique ligands**:
37 Suzuki chemoselectivities, 24 Heck regioselectivities, 40 PHOSS C assay responses
and 36 PHOSS D assay yields. These are 4, 4, 9 and 8 coarse ligand families,
respectively. QPhos 330 has a graph/coordination conflict; 401 has a P-stereo
conflict. Both are excluded by identity criteria. Missing source cells remain
missing. The descriptor panel has 78 ligands because it also contains diagnostic
and reused-source identities, not 78 new independent experiments.

Each endpoint has its own leave-family-out outer validation. Families use the P
first-shell elemental and alkyl/aryl substituent classes, assigned from structures.
Conformers never become experimental rows. All scaling and missing-feature
imputation use training data only. Inner grouped validation chooses ridge alpha
from [0.01, 0.1, 1, 10, 100, 1000]. No outer outcome chooses a descriptor, radius,
conformer or energy method. Exact fold membership, inner scores, fitted scales,
coefficients, ranks, condition numbers and predictions are saved.

Within each endpoint the reported conditions are effectively fixed, so the
experimental baseline is the training mean. No between-reaction pooling creates
an artificial condition predictor. Source electronic features are predeclared
P NBO charge, HOMO and LUMO energies, with source ensemble provenance.

There are 23 retained models per endpoint, **92 model specifications and 3,151
held-out predictions**. Nested validation entails multiple fits per specification.
Ridge compares all feature groups;
OLS, lasso, elastic net, two-component PLS, fixed random forest and fixed gradient
boosting compare single versus mean-only five-feature panels. Lasso/elastic net
have the same training-only selection structure; RF/boosting use fixed protocol
settings. No neural network or unmotivated Gaussian-process kernel was added.
No secondary estimator is selected as a replacement primary winner.

## Registered model-family results

RMSE below uses identical admitted observations within each row. Yield units are
percentage points; selectivity units are author-derived kcal/mol, not independently
measured activation barriers.

| Endpoint (n) | Mean baseline | Single (5) | Mean only (5) | Ensemble (25) | Regional single (11) | Regional mean (11) | Radius (12) | Electronics (3) | Mean + electronics (8) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Suzuki (37) | 2.052 | 1.909 | 1.726 | 1.527 | 16.466 | 1.794 | 1.600 | 2.674 | 1.845 |
| Heck (24) | 0.867 | 1.340 | 1.117 | 0.670 | 1.749 | 0.981 | 1.313 | 1.261 | 0.859 |
| PHOSS C (40) | 32.188 | 28.287 | 31.013 | 30.155 | 43.652 | 28.475 | 28.085 | 33.748 | 30.538 |
| PHOSS D (36) | 21.924 | 21.732 | 21.561 | 21.597 | 22.004 | 21.776 | 21.645 | 22.013 | 21.562 |

The ensemble panel improves both older selectivity tasks but worsens PHOSS C.
PHOSS D predictions are generally poor and barely improve on the training mean.
R² for the 25-feature ensemble is 0.358, 0.038, 0.003 and −0.126 in table order.
The same-dimensional mean-only control is less convincing than the 25-feature
panel. Equal estimator and tuning budgets do not make 25 versus 5 features equal
in effective capacity; the additional summaries also add collinearity.

Full MAE, RMSE, R², signed bias (prediction minus observation), Pearson and
Spearman correlations, residual quantiles and family-level metrics are retained
in the CSV/JSON artifacts. Negative R² and negative correlations are preserved.
R² here compares pooled held-out predictions with the overall response mean;
the training-mean baseline is separately cross-fitted and can itself have negative
R². Singleton-family correlations are undefined and represented as missing.

## Paired uncertainty and multiplicity

The following comparisons resample **families** 10,000 times, seed 20261129,
using identical saved predictions. ΔRMSE is candidate minus single-state ridge;
negative favors the candidate. Exact one-sided family sign-flips act on paired
squared-error differences. These intervals do not refit the models and do not
capture all uncertainty from dependent training folds or tuning. The four-family
tests have very coarse p-value resolution. No multiplicity adjustment or
confirmatory external claim is implied.

| Endpoint | Ensemble ΔRMSE [95% interval] | Exact p | Radius ΔRMSE [95% interval] | Exact p |
|---|---|---:|---|---:|
| Suzuki | −0.383 [−0.527, −0.283] | 0.0625 | −0.309 [−0.594, −0.028] | 0.0625 |
| Heck | −0.670 [−1.003, −0.342] | 0.0625 | −0.027 [−0.180, +0.055] | 0.3125 |
| PHOSS C | +1.868 [−3.156, +4.773] | 0.7656 | −0.201 [−3.876, +2.918] | 0.3652 |
| PHOSS D | −0.135 [−1.590, +0.079] | 0.1016 | −0.088 [−1.838, +0.352] | 0.4531 |

![Paired comparisons, including unfavorable effects](figures/paired_comparisons.png)

The isolated PHOSS D mean-only comparison has a small nominal p=0.043 and
interval below zero, but the practical difference is −0.171 percentage point,
absolute prediction remains poor, and the comparison belongs to a large
retrospective panel. It is not promoted to a primary finding. Calibrated
per-prediction intervals are not reported: so few dependent families and severe
out-of-domain observations do not justify a reliable nominal coverage claim.

## Instability, influence and extrapolation

The certified regional single-state model predicts **102.85 kcal/mol** for the
Suzuki CyJohnPhos observation 3.32, and **−111.24%** for PHOSS C JackiePhos with
observed assay response 80.3%. These predictions are retained without clipping.
Suzuki's relevant fit has condition number about 241 and very small training
feature scales; analogous problems appear in the Heck and yield folds. This is
a strong warning about model extrapolation, not a physically plausible energetic
or yield prediction.

![Unclipped held-out predictions](figures/heldout_predictions.png)

Saved fold diagnostics count test features outside training ranges and report
rank/condition, coefficients and fold errors. The paired cluster resampling and
per-family residuals expose influential groups without selectively removing them.
A structure-only Murcko-scaffold subdivision yields 14, 10, 28 and 25 groups.
Single/ensemble RMSE becomes 1.743/1.367, 0.840/0.511, 28.995/35.326 and
22.063/21.950, respectively. The PHOSS C negative result remains. This split is
less conservative for broad-family extrapolation and is explicitly secondary.

Including conflicting 401 in a separate diagnostic lane gives PHOSS C
single/ensemble RMSE 28.028/29.708 and PHOSS D 21.425/21.293. It does not reverse
the overall interpretation or authorize admitting 401 to the conservative lane.
No exact duplicate connectivity was found among the 79 mapped IDs. Shared
identities across different endpoints are never claimed as independent molecular
diversity, and the endpoints are never pooled.

Combined steric/electronic ridge improves on electronic-only ridge at the point
estimate in all four endpoints, but electronics alone is often worse than the
training mean. Added capacity, correlated features and the absence of external
validation preclude a general claim of incremental information. The corresponding
paired intervals are retained with all other comparisons.

## Conformer preparation and energy models

On the fixed six-ligand subset, with three held-out families, the training-mean
RMSE is 2.972 kcal/mol. Original-first, original-mean, MMFF-first-retained,
MMFF-mean, MMFF-weighted, xTB-mean and xTB-weighted RMSEs are, respectively,
3.904, 4.132, 3.980, 3.897, 3.663, 3.721 and 3.754. All have negative R²;
none outperforms the baseline. These methods have different conformer coverage,
so their differences do not isolate energy quality.

The H2 comparison isolates weights on identical xTB geometries: MMFF weights
give RMSE 3.545 and xTB weights 3.754, Δ=+0.209 [−0.335,+0.573], p=0.625.
The force-field result here differs from the full MMFF ensemble because the
geometries and membership are different. Temperature and ±0.5/±1 kcal/mol energy
perturbation results are retained; they are sensitivity analyses, not observed
population uncertainty. See [QUANTUM_CONFORMER_STUDY.md](QUANTUM_CONFORMER_STUDY.md).

## Exposure and primary external status

The protocol was hashed before new numerical curation. Subsequently some 2023
external table values appeared in a retrieved source excerpt; this exposure is
logged. Publisher/preprint retrievals failed to provide a reliably matched
complete structure set, and older/newer conditions differ. No guessed structures
were joined, no external predictions were scored, and no retrospective dataset
was substituted as the primary test. Cadge was already outcome-aware before this
campaign. The present work therefore provides reproducible retrospective
validation and an unsuccessful external-validation attempt, not a blinded
prospective experimental success.
