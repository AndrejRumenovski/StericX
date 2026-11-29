# Experimental dataset registry

Newly curated means new to this campaign's source pipeline, not unseen by the
literature or fully blinded during curation. Responses remain separate by
reaction and endpoint. Conformers and repeated analytical measurements do not
increase the number of independent ligand observations.

| Source and reaction | Ligand-level measured rows | Structures / energies | Admission |
|---|---:|---|---|
| Niemeyer, Milo, Hickey, Sigman, *Parameterization of phosphine ligands reveals mechanistic pathways and predicts reaction outcomes*, [10.1038/nchem.2501](https://doi.org/10.1038/nchem.2501), Suzuki chemoselectivity | 37 measured of 38 drawn ligands | All 38 graphs mapped by named substituents/drawings to the original Kraken workbook and original conformers. Published author-derived ΔΔG in SI Table S11. | Retrospective secondary dataset. Table S7 replicates and Table S11 author modeling responses are distinct evidence; do not silently substitute. |
| Same publication, Heck regioselectivity | 24 ligand-level means, each with three analytical replicates in Table S13 | Same verified connectivity mapping. | Separate retrospective endpoint; 72 replicate entries are not 72 independent ligands. |
| Gensch et al., *Design and Application of a Screening Set for Monophosphine Ligands in Cross-Coupling*, [10.1021/acscatal.2c01970](https://doi.org/10.1021/acscatal.2c01970), PHOSS C, Suzuki coupling | 41 measured | Kraken IDs and original ensembles. | New publication source, retrospective curation. Source calls the response assay yield; the LC formula estimates conversion, not isolated yield. |
| Same publication, PHOSS D, Buchwald–Hartwig coupling | 38 measured | Same library mapping. | Separate assay-yield endpoint; structural exclusions apply before fitting. |
| Same publication, PHOSS A / B | 50 / 52 | Same library mapping. | Reused Science 2021 experiments, already historically inspected. Tabulated but not counted as independent new experiments or used as new primary tests. |
| Matsuoka, Harabuchi, Nagata, Maeda, *Highly chemoselective ligands for Suzuki–Miyaura cross-coupling reaction based on virtual ligand-assisted screening*, [10.1039/D3OB00398A](https://doi.org/10.1039/D3OB00398A) | 32 older ligands plus 30 new screenings; source reports 31 + 22 quantified selectivities | Author preprint SI text and experimental protocol accessible; reliable complete external structure mapping not recovered. | Registered external test attempted but not evaluable. Eight new screens have insufficient product yield for selectivity. Nine total excluded by the publication. No fabricated response/graph joins. |
| Cadge, Hart, Walroth, Mack, Sigman, *Bisphosphine ligand conformer selection to enhance descriptor database representation: improving statistical modelling outcomes*, [10.1039/D5SC04691B](https://doi.org/10.1039/D5SC04691B) | Frozen author matrices contain 63 unique Hayashi–Heck ligand IDs and 42 unique sulfonimidamide aryl-carbonylation IDs | Author repository supplies PdCl2-complex geometries; matrices contain outcome-selected electronic features. | Historically inspected; not a new independent test. The publication states that SIA feature selection consulted test-set importance. Reusing that four-feature matrix cannot give an untouched test. Two-donor complex mapping also remains outside the admitted free-monophosphine lane. |
| Cadge et al., nickel hDA, [10.1021/jacs.5c09948](https://doi.org/10.1021/jacs.5c09948), corrected [10.1021/jacs.5c18763](https://doi.org/10.1021/jacs.5c18763) | 12 quantified ee records; 11 historically usable structures | 135 original usable conformers; approximate historical MMFF lane; new quantum diagnostic subset. | Outcome-aware historical benchmark only. Missing 906 and structural conflicts remain explicit. |
| Jorner, Brinck, Norrby, Buttar, *Machine learning meets mechanistic modelling for accurate prediction of experimental activation energies*, [10.1039/D0SC04896H](https://doi.org/10.1039/D0SC04896H) | Publication reports 449 rate constants, 443 successfully modeled | SNAr reactants, conditions and mechanistic calculations, not a phosphine-ligand experiment. | Investigated and rejected for the present ligand hypothesis: an incompatible response/structure domain cannot inflate the validation sample. |
| Ardkhean, Roth, Maksymowicz, Curran, Peng, Paton, Fletcher, *Enantioselective Conjugate Addition Catalyzed by a Copper Phosphoramidite Complex: Computational and Experimental Exploration of Asymmetric Induction*, [10.1021/acscatal.7b01453](https://doi.org/10.1021/acscatal.7b01453) | Not counted: complete experimental row/structure mapping was not curated | Publisher lists experimental/modeling SI and stationary-point coordinates/absolute energies. Cu coordination and binaphthyl stereochemistry matter. | Investigated as an enantioselectivity candidate. This reaction cannot substitute for the registered Suzuki external experiment; published correlations are not independent validation of StericX. |

The normalized new-source table contains **140 measured ligand–reaction rows**
across the four secondary endpoints above, plus 102 historical reused rows and
83 explicit blank PHOSS cells. There are 325 total normalized rows and 79 mapped
ligand identities across all six ingested tables. Source tables, retained older
matrices and hypothetical molecular libraries are not pooled into a single
sample-size claim. The aspirational hundreds-of-new-observations target was not
met with fully admitted, independent chemistry.

Conditions and measurement handling:

- 2016 Suzuki: Pd2(dba)3/phosphine, THF/KF, room temperature, 24 h; numeric
  temperature not verified. Keep the author's apparent ΔΔG in kcal/mol without
  inventing a temperature. Table S11 response rounding is 0.01 kcal/mol.
- 2016 Heck: Pd(OAc)2 2 mol%, ligand 5 mol%, DMA/DIPEA, 90 °C, 24 h;
  GC product ratio, author-derived 1,1-/1,2- apparent energy. Retain three
  replicate values and their source-reported mean. Mean rounding is 0.001 kcal/mol.
- PHOSS C: Pd 4 mol%, ligand 8 mol%, K3PO4/toluene, 110 °C, 20 h.
  PHOSS D: Pd2(dba)3 0.1 mol%, ligand 0.5 mol%, K3PO4/tBuOH, 120 °C, 20 h.
  Values are reported to 0.1 percentage point; blanks stay missing and printed
  0.0 stays a reported assay value, not proof of exact zero conversion.
  No numerical experimental uncertainty or detection limit is invented.
- 2023 new Suzuki: Pd2(dba)3 1.5 mol%, ligand 3 mol%, THF/aqueous KF,
  70 °C, 12 h, robotic screening and GC internal standard. Different conditions,
  unresolved source sign/structure mapping, and partial table exposure prevent
  calling this an untouched, directly exchangeable external test.

For each ingested observation, `ingest.py` stores DOI, exact SI table/page,
source SHA-256, ligand mapping, endpoint, units, conditions, temperature status,
rounding, missingness and exposure classification. Original source files and
per-download HTTP receipts are retained in `sources/`. Two PHOSS SI table pages
and the final previously ambiguous 2016 ligand drawing were visually checked
against extracted text. Ligand 38 is para-vinyldiphenylphosphine (Kraken 86),
not an assumed P–vinyl substituent.

Usage: PHOSS supporting files declare CC BY-NC 4.0; the 2023 RSC article declares
CC BY-NC 3.0. Other source-specific notices remain with retrieved files; public
download does not imply unrestricted commercial reuse. Failed HTTP 403/404/500
retrievals, preprint-only evidence and absent final-version equivalence are
documented, not replaced by guessed data. The original Kraken workbook is used
for source identity and predeclared electronic features only.
