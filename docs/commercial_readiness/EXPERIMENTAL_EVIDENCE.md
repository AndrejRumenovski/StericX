# Experimental evidence and electronic-panel ablation

StericX calculates molecular features; reaction prediction remains research.
This campaign reproduced every historical prediction in the original electronic,
equal-capacity steric and substrate-only controls with **zero numerical difference**.
The follow-up protocol was committed as `a818928a` before fitting. See the
[locked protocol](ELECTRONIC_ABLATION_PROTOCOL.md),
[controller](electronic_ablation.py), [full results](results/electronic_ablation.json)
and [execution receipt](results/electronic_ablation_process.json).

## Exact original panel and validation

The three electronic features are spatial HOMO (eV), spatial LUMO (eV), and
donor GFN2-xTB atomic charge (e), extracted from the original free-ligand results.
The original model also includes the published substrate oxidative-addition
covariate. It is not a three-input ligand-only predictor. The matched steric
control uses L, B1 and finite-grid percent buried volume, with the same covariate.

There are 390 observations but only sixteen ligand identities and three
operational families: acyclic (140 observations), adamantyl (100), cyclohexyl
(150). `acyclic` also contains benzyl substituents. Outer validation holds out an
entire family. Nested ridge selection uses the two remaining families and the
original six-alpha grid; all scaling is fit on training rows only. No held-out
ligand enters training. Preprocessing still weights repeated ligand observations
as in the original experiment; these are not 390 independent ligand samples.

Errors below are in ln of the reported rate scale. No uncertain source caption
unit is converted. No feature is added and no new model family is fitted.

| Electronic subset | Primary RMSE, with covariate | Primary R² | RMSE without covariate | RMSE with fixed alpha=1 and covariate |
|---|---:|---:|---:|---:|
| HOMO | 0.8348 | 0.7972 | 1.4332 | 0.8343 |
| LUMO | 1.8007 | 0.0564 | 2.0091 | 1.7873 |
| Donor charge | 1.7501 | 0.1087 | 1.9897 | 1.6554 |
| HOMO + LUMO | 0.7042 | 0.8557 | 1.3503 | 0.7044 |
| HOMO + charge | 0.9201 | 0.7537 | 1.6065 | 0.8356 |
| LUMO + charge | 1.7447 | 0.1142 | 1.9441 | 1.6489 |
| Full original panel | **0.7117** | **0.8526** | 1.5437 | 0.7121 |
| Original three-feature steric control | 1.5769 | 0.2765 | — | — |
| Substrate covariate alone | 1.7529 | 0.1059 | — | — |

HOMO carries most of the ligand signal in this analysis. Adding LUMO improves
the point estimate; charge provides no demonstrated incremental improvement over
HOMO+LUMO. The 0.0075 RMSE difference between that pair and the full panel does
not establish a significant discovery. All seven subsets are reported; the
lowest score is not retroactively designated a primary model. The substantial
loss without the covariate rules out attributing the original performance solely
to electronic ligand descriptors.

## Composition, influence and capacity

The original full panel has family RMSE 0.7293 (acyclic), 0.7984 (adamantyl), and
0.6288 (cyclohexyl), with respective biases −0.3464, +0.4696, +0.0703. Each outer
fit selects alpha=0.01 and has effective fitted degrees of freedom approximately
5 (four inputs plus intercept). Fixed alpha=1 gives nearly the same full-panel
score; tuning alone does not explain that result. This is linear capacity, not
a measure of chemical generalization.

Across sixteen leave-one-ligand-deleted refits, RMSE ranges from 0.6316 to 1.4009.
Removing PBn(Ad)2 or PBnCy2 gives 1.4009 or 1.3893, respectively. Removing
P(tBu)Ad2 gives 0.6316. These diagnostics change both training composition and
the scored sample; they are sensitivity analyses, not independent test scores.
All refits, identities and failures (none) are retained. The largest original
residual is +3.9394 for `Lu2022:r31:c36`; it contributes 7.86% of total squared
error, and the five largest contribute 13.80%. No primary observation is removed.

Ligand-level Pearson correlations are +0.1303 (HOMO/LUMO), −0.4052 (HOMO/charge)
and −0.0079 (LUMO/charge). Corresponding Spearman values are −0.3088, −0.3265,
+0.2971. Three benzyl ligands have LUMO near −6.0 eV, while the other thirteen
lie near −4.0 to −4.25 eV. Low global linear correlation does not remove family
composition or extrapolation concerns. This analysis cannot establish mechanism.

## Preserved negative and conflicting evidence

The [original campaign](../coordination_electronics/FINAL_REPORT.md) retains the
original-source conflict (3.853 versus 3.833 in one rate cell), separate
conflict-excluded sensitivities, missing original source-set-2 supplement, eight
topology disagreements and all secondary model failures. Combined seven-feature
free-ligand models were worse than electronics alone. Approximate electronic
ensemble weighting did not establish better prediction; the unweighted mean
experiment had RMSE 5.5808. Those results and their protocols remain unchanged.

The independent-publication nickel hDA study is an already exposed retrospective
benchmark, not an untouched validation set for this panel. Its eleven usable
ligands gave a favorable single-predictor ensemble-minimum point estimate but
an interval spanning no improvement and a four-family sign-flip p=0.25. Larger
feature panels and generated MMFF-weighted means did not establish general
benefit. Stereochemical conflicts, missing ligand 906, approximate energies and
the corrected publication are preserved in the
[experimental report](../experimental_validation/FINAL_REPORT.md).

## Continued external-data investigation, 7 December 2026

The [prior dataset registry](../predictive_chemistry/DATASET_REGISTRY.md) remains
authoritative for already inspected studies. Matsuoka's Suzuki study has a
different response and unresolved complete structure mapping; it cannot be
quietly treated as an electronic-rate test. The bisphosphine conformer study
provides [code](https://github.com/SigmanGroup/BisphosphineConformerSelection)
and [calculation archives](https://doi.org/10.5281/zenodo.15690854), but involves
two-donor complexes and previously outcome-selected panels. The publication and
SI explicitly identify these resources; the Zenodo page was unavailable through
the current browser extraction route. No missing structures are guessed.

A new candidate was located: Das et al., [50,688 C–N coupling reactions](https://doi.org/10.1021/jacs.6c05959).
Its [ORD deposition](https://open-reaction-database.org/datasets/ord_dataset-805ad863feef48579d95d86a728035f4)
was downloaded locally through the public Git LFS endpoint. The 5,160,876-byte
Parquet file exactly matches the published LFS SHA-256; it contains 50,688 unique
non-null reaction IDs and binary ORD reaction messages. See the
[file/provenance audit](results/external_candidate_ord.json),
[listing](results/ord_listing.json) and [LFS pointer](results/ord_pointer.json).
This is a feasible future structured-data source. Chemical mapping, native solver
outputs, ligand-independent partitions and mechanistic/condition strata still
require a prospectively defined study. It is a C–N yield dataset, not a direct
Sonogashira rate replication. No new predictive score is claimed.

The ORD repository declares CC BY-SA 4.0; its terms and source-specific rights
must be considered for redistribution. The downloaded dataset stays outside
all distribution candidates. A [TU Delft bisphosphine dataset](https://doi.org/10.4121/E77CDDF1-7FFC-4CBB-A3C9-BF8ADC352192.V1)
is another documented candidate; its landing-page extraction failed here.
Access failures, metadata-level checks and complete chemical validation are
distinct outcomes. Neither public accessibility nor an article's claimed model
performance is independent validation of StericX.

## Reproduction and supported conclusion

Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 .venv/bin/python
docs/commercial_readiness/electronic_ablation.py` with the frozen local source
inputs and versions in [the prefit lock](results/electronic_ablation_prefit.json).
The controller refuses to overwrite an existing run directory or report. Restore
an isolated checkout/run directory for a fresh reproduction. Every prediction,
fold membership, fitted scale, coefficient, selected alpha and sensitivity is
retained; the historical fixtures are not updated.

Supported: the original small electronic panel retains its strong association
within this selected series under the original grouped protocol. Restricted:
the association depends on substrate information and ligand composition.
Unsupported: general reaction prediction, mechanistic causality, physical
ensemble populations, or independently validated pharmaceutical superiority.
