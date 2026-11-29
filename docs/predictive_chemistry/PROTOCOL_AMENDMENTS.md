# Protocol and exposure ledger

The immutable v1 protocol and hash remain unchanged. No primary model has yet
been fitted or evaluated at the following amendments.

1. Source identification: the older Suzuki selectivity experiment is Sigman's
2016 *Parameterization of phosphine ligands reveals mechanistic pathways and
predicts reaction outcomes*, DOI 10.1038/nchem.2501, not PHOSS. The original
L1–L32 versus newly measured L33–L62 split is unchanged. PHOSS (2022) is a separate
yield dataset and will be analyzed separately. Its A/B rows reuse the historically
inspected Science 2021 data and cannot be counted as independent new experiments.
2. Exposure during curation: a diagnostic filter intended to print headings also
printed part of the external SI numerical table (L33–L42) after protocol lock.
No feature, split or estimator has been changed in response. Consequently this
is a **locked, one-shot external source validation with partial curation exposure**,
not a fully blinded untouched-label experiment. The web-extracted author preprint
SI is retained when direct publisher/preprint downloads fail. Final publication
equivalence must be established or its absence stated.
3. Historical identity/quantum diagnostic subset, selected before new calculations:
401, 1058, 2063 (configuration conflicts), 723 (encoded P reference), 785 (small
distributed conformer variation), 2062 (flexible phosphoramidite). Up to three
retained MMFF states from historical seed 20261124, lowest energy first, plus
the first original-library state, are optimized independently using GFN2-xTB.
These outcomes are historically known; all resulting models are retrospective.
This supplement does not replace the development-only quantum subset in v1.
4. PHOSS secondary analysis: independently enumerate Table S1; model C and D
assay yield separately, as their reactions differ. A/B may be tabulated but are
historical reuse. Grouped nested ridge uses the same grids and conventional,
ensemble, regional and radius panels as v1. These results are retrospective
because the numerical table was read during source admission. No PHOSS model
is substituted for the primary selectivity comparison.
5. Source conditions differ: the 2016 Suzuki SI describes room temperature,
24 h, THF and KF; the 2023 experiments use 70 °C, 12 h and aqueous KF/THF.
The numerical value of the older room temperature and cross-source product-sign
mapping have not been established. The 2016 author-derived Table S11 response is
therefore a separate retrospective endpoint. Its values are not silently replaced
by Table S7 replicate means or converted using an invented temperature.
6. The first quantum selection file inadvertently included six Buchwald ligands
omitted by the 2023 study. Before generation or model fitting, selection v2
applied that source-defined exclusion. The resulting fixed IDs are 21, 80, 79,
15, 62 and 64. The old selection file remains retained. THF ALPB and DFT
sensitivity both use the first two MMFF-selected states of IDs 21 and 80.
7. Original exports sometimes permute atom order. The Rust ensemble checker
rejected these unaligned inputs. A separately stored isomorphic atom-order lane
maps every conformer to its first export and asserts exact coordinate preservation.
No original file is changed. QPhos 330 cannot be reliably mapped from its haptic
Fe source graph to its disconnected exported representation and is excluded.
401 retains the previously documented P mismatch and is excluded from the
conservative new-data models. All rejected inputs and first-attempt logs remain.
8. Certified regions are evaluated for every accepted original conformer at
3.5 Å; radius profiles at 3.0/3.5/4.0/4.5 Å use the first source state. Thus D
has both single and arithmetic-mean comparisons, and E is a single-state
comparison only. This fixed scope is set before new model fitting, without
selecting radii or frames from outcomes. All three donor-neighbor frames are used.
9. Secondary estimator specification before fitting: lasso and elastic net use
alpha [0.001,0.01,0.1,1,10], elastic-net l1 ratio 0.5; PLS uses two components.
OLS, RF and gradient boosting use the settings in v1. These models are compared
only on B_single and equal-dimensional C_mean. Ridge remains the registered
model family. No secondary result replaces the unavailable external primary.
10. Generated-lane preparation v1 listed retained conformers by MMFF energy,
which inadvertently made its first-state descriptor an energy-selected state.
The retained-state population and xTB selection are unchanged in v2; the full
ensemble is ordered by embedding identifier so its first state is the first
retained embedding. Both outputs remain. A first embedding discarded as a genuine
duplicate is not reintroduced. This implementation correction was made before
generated-versus-published predictive comparison. The six-ligand matched-geometry
H2 diagnostic had already been run; its weighted populations are unaffected and
it remains explicitly retrospective.
11. Native profiles for 104, 327 and 340 exhausted 1,048,576 cells at 4.5 Å,
with absolute total-volume bounds of 0.060–0.071 Å³. The complete-case v1
model run excluded those three panels and is preserved. A source-locked retry
for exactly these failed first-state profiles doubles the budget to 2,097,152
cells while keeping the 0.05 Å³ tolerance, geometries, radii and frames unchanged.
No descriptor or estimator is selected from the model outcomes. If successful,
the all-admitted v2 run supersedes v1 for coverage; both model results remain.
