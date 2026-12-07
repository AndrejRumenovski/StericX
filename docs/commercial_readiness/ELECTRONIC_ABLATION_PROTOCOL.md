# Locked electronic-feature ablation

This follow-up is defined before fitting its ablation models. It investigates
the existing Sonogashira result, not a new production prediction capability.
Inputs are the exact 390 observations, sixteen ligands and three operational
families in `coordination_electronics/models_v1`. The original panel is spatial
HOMO (eV), spatial LUMO (eV) and donor GFN2 atomic charge (e), each from the
free-ligand GFN2 calculation. Every original panel also contains the published
substrate oxidative-addition covariate. No new descriptor is introduced.

Primary analysis uses all seven nonempty subsets of the original three
electronic features. Controls are the substrate covariate alone and the original
three-feature free-steric control (L, B1, buried volume). All use the same
leave-family-out outer partitions. All observations for a ligand remain on one
side of each split. Scaling is fit only on training observations. The original
ridge grid is [0.01, 0.1, 1, 10, 100, 1000]; nested selection minimizes mean
inner-family MAE, with the original smaller-alpha tie rule. Each outer training
fold has only two families; this small-group limitation is preserved.

Before interpreting any ablation, reproduce all original full-electronic,
equal-capacity steric and covariate-only predictions to absolute 1e-10. Record
every residual and fail the reproduction gate rather than replacing a reference.
The original reported RMSE/R² of 0.7117/0.8526 and steric RMSE 1.5769 remain
historical results whether or not this gate passes.

Predefined sensitivities:

1. Repeat the seven electronic subsets without the substrate covariate, using
   exactly the same outer/inner partitions and training-only preprocessing.
2. Repeat the seven subsets with a fixed ridge alpha of 1 and the covariate,
   to examine sensitivity to tuning without adding model families.
3. Refit the full original electronic panel after deleting each entire ligand
   in turn, retaining the original family labels. Report all deletions and any
   fold that cannot be fit. These are influential-cluster diagnostics, not new
   independent validation datasets.
4. Report per-family/per-ligand errors, training coefficients/scales/selected
   alpha, effective fitted degrees of freedom and ligand-level Pearson/Spearman
   correlations. Correlations use sixteen unique ligands, not 390 repeated rows.
5. Report the largest individual residuals and their contribution to the full
   panel's squared error without deleting observations from the primary score.

All panels, failures and unfavorable results are retained. No best subset is
retroactively designated the primary model. No multiplicity-adjusted discovery
or mechanistic attribution is claimed. The operational `acyclic` family also
contains benzyl substituents, and the substrate covariate is itself a published
prediction. The existing source-cell conflict, narrow ligand coverage, absent
untouched external dataset and lack of physical population validation remain.

The controller hashes this protocol, original controller/data/panels/predictions,
its own code and numerical-library versions into a prefit lock before fitting.
It stores all training/test identities so partition equivalence and leakage
can be independently inspected. External data acquisition remains a separate
task; no new data are silently blended into this locked analysis.
