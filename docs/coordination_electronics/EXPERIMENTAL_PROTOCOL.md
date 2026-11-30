# Prospective campaign protocol

Frozen before new response tables, quantum calculations or model fitting. This is
a computational campaign with published experimental measurements; no new wet-lab
experiment is implied. Prior StericX outcomes are already exposed. Reading the
Lu et al. abstract/main article exposed aggregate performance and a few outliers;
its published external split is therefore not an untouched prospective experiment.

Primary hypotheses: H1 coordinated sterics improve held-out prediction over free
sterics; H2 electronics add information; H3 combined coordinated features improve
prediction; H4 coordinated ensembles improve single-state predictions; H5
training-only domain diagnostics flag unreliable predictions at reported coverage;
H6 useful prediction transfers to independently collected experiments. Each will
be classified supported within scope, promising but inconclusive, unsupported,
contradicted within scope, or not evaluable. Association does not imply causation.

Candidate datasets, fixed before numerical inspection:

| Source | Role and admission |
|---|---|
| Niemeyer Suzuki/Heck and PHOSS C/D | Historical retrospective reliability replay; 137 previously admitted observations; retain original exclusions and units |
| Lu et al., Chem. Sci. 2022, DOI 10.1039/D2SC00174H | Primary new-source candidate: Sonogashira rates with 17 phosphines and published free/mono-/bis-Pd structures, if source mapping is verified. Its substrate-set transfer is a published external split, not a new blinded test |
| Matsuoka et al., DOI 10.1039/D3OB00398A | Revisit failed prior external source; previously exposed values remain exposed |
| McMullin et al., DOI 10.1039/C4DT01758G | Published Pd structures/method sensitivity, not a fabricated experimental response dataset |
| tmQM, DOI 10.1021/acs.jcim.0c01041 | Published computational geometry/electronics reference only; not experimental reaction outcomes |

Admission requires traceable structure identity, donor mapping, method, charge,
spin convention and observed response. Missing/conflicting records are retained
with reasons. No guessed join, selective deletion of outliers, or filling missing
outcomes. A newly generated complex is explicitly a model unless independently
established for the experiment. All dataset/source hashes precede fitting.

Compare on the identical intersection of eligible observations and fixed splits:
A training mean/experimental covariates; B free sterics; C coordinated sterics;
D electronics; E free sterics plus electronics; F coordinated sterics plus
electronics; G ensemble summaries when multiple chemically comparable states
exist. Primary steric panel is L/B1/B5/total buried volume; electronic panel is
HOMO/LUMO/donor charge using one method and charge scheme per panel. Derived gap
is reported but omitted from this regression panel because it is exactly redundant.
Regional/radius/dipole/metal-distance extensions are secondary. Include matched
feature-count controls. Source ESP/reference panels remain separate from newly
calculated orbital/charge panels. Mono- and bis-ligated species are different
chemical representations, not interconvertible conformers in an energy ensemble.

Primary estimator is ridge with alpha [0.01,0.1,1,10,100,1000]. Outer holdouts are
ligand families; inner grouped validation tunes alpha and training-only scaling.
For repeated ligands across substrates, all observations of a ligand stay in its
outer group. Families derive from donor substituent alkyl/aryl connectivity;
scaffold and substrate-family splits are separate sensitivities. Common substrate
covariates, if justified by the source, are identical across A–G. No response-driven
structure, spin, conformer or feature selection. Secondary OLS, elastic net
(l1_ratio=.5, same alpha grid), PLS (at most 2 components), Huber and fixed-capacity
Gaussian process comparisons use the same splits; infeasible fits stay failures.

Report MAE/RMSE/R²/bias, family metrics, residuals, raw predictions, condition/rank,
all-fold error and accepted-only error with coverage. Paired comparisons use
10,000 family resamples of fixed cross-fitted predictions (seed 20261130); these
are descriptive intervals, not full-refit or calibrated predictive intervals.
Retain all variants; do not promote a retrospective winner to primary.

Domain methods: training-range violations, standardized nearest-neighbor distance,
regularized Mahalanobis distance, ridge leverage, ligand-family novelty and
scaffold similarity where available. Numerical thresholds derive exclusively from
training feature geometry (leave-one-identity-out nearest distances, 95th percentile;
95th percentile training regularized distances; range violations explicitly count).
Thresholds are not tuned against outer errors. Compare warning policies, including
their coverage. A novel held-out family is always labeled novel, never described
as calibrated in-domain solely because a numerical distance is small. No clipping.
For fractional assay responses, a secondary logistic-mean model uses the actual
bounded response and fitted logit mean; no arbitrary endpoint pseudocount.

Quantum selection is outcome-independent: small representative published complexes,
including monodentate and bidentate systems, followed by a feasible matched ligand
panel. Start with validated coordinates; explicit charge/multiplicity required.
GFN2-xTB is a geometry/descriptor approximation, not a trustworthy spin-gap oracle.
Small Pd and Ni representative subsets receive DFT checks with explicit basis/ECP,
dispersion and solvent settings; Ni spin alternatives are separate calculations.
Reject failed optimization/connectivity/stereo checks; preserve all attempts.
Frequency evidence is required before asserting a confirmed minimum.

New Rust paths are tested against independent equations/parsing and external data.
All 128,021 historical outputs must replay exactly. Profiling uses named workloads;
ordinary-load diagnostic times do not establish a controlled speedup. Any controlled
timing window follows completion of other work and the user's quiet-window rule.
