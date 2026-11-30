# Structure-driven protocol clarifications

This ledger supplements, and never rewrites, the frozen original protocol.
No new campaign model has been fit at the time of these entries.

1. Lu2022's 17 phosphines are all trialkyl under the original first-shell
alkyl/aryl definition. A one-family split cannot train a model. The primary
available subclass holdout will therefore use **acyclic / cyclohexyl-containing /
adamantyl-containing**, with adamantyl taking priority when both ring types occur.
This is an explicit scope limitation: broad phosphine-class transfer is not tested.
The fully structural first-shell branching/ring partition (15 groups, mostly
singleton identities) and leave-ligand-out are secondary diagnostics. Repeated
substrates never turn a ligand into multiple independent identities.

2. P(sBu)3 is excluded from primary matched free/PdL/PdL2 models because geometry
mapping finds a homochiral bound state versus heterochiral free/mono states. The
source SMILES does not specify those stereocenters. A source-as-distributed
sensitivity may retain it, with the confounding explicitly labeled.

3. A fixed published substrate OA predictor is available. It may be used as a
common covariate across A–G; its source coefficients were fit to separate oxidative
addition measurements, not the current Sonogashira rates. Also report a mean-only
baseline and an experimental identity/substrate baseline where the split permits
it. The published substrate-set 1→2 split remains a previously published external
transfer exercise with exposed source results, not a genuinely untouched test.

4. Only one geometry per ligand/species is distributed in the matched panel.
PdL and PdL2 differ in stoichiometry and cannot be pooled as conformer ensembles.
New same-species optimizations from independently justified initial geometries
will form a separate ensemble lane; source single states cannot evaluate H4 alone.
