# Structure and experimental evidence registry

The portable [machine registry](results/structure_registry.json) contains all 51
published Lu structures and three symmetry-expanded Ni crystals, including exact
source hashes, full atom mappings, donor indices, ligand partitions and origin.
Their original XYZ bytes are in [results/structures](results/structures).
Generated and rejected calculations are separately recorded in the evidence
archive; they never replace a deposited structure.

| Source/category | Count | Identity and state | Geometry/method/experimental relationship |
|---|---:|---|---|
| Lu 2022, published computation | 17 free +17 PdL +17 PdL2 | Same 17 phosphine identities; charge 0 and singlet explicitly selected for new calculations; neutral Pd model implies Pd(0), d10 | Publisher XYZ and workbook obtained through Europe PMC; no experimental crystal claim |
| COD 2012029, experimental | 1 | Ni(dppe)Cl2, Ni(II), neutral; computational singlet hypothesis | C at 150 K; reconstructed from deposited symmetry |
| COD 2012030, experimental | 1 | Same chemical formula | C at 293 K; a different crystal and chelate handedness |
| COD 2012031, experimental | 1 | Same chemical formula | A at 150 K |
| Source-seeded GFN2 models | 9 Lu +2 Ni/free-dppe attempts | Explicit source identity/charge/spin | New gas-phase optimization, not published coordinates; one isolated-dppe topology conflict excluded |
| ETKDG-seeded PdL models | 48 attempts | 16 eligible ligands ×3 fixed seeds, neutral singlet PdL | 40 admitted states across 15 ligands; eight rejected/suspect states retained |
| ALPB-THF GFN2 models | 3 | P(iPr)3 free/PdL/PdL2, neutral singlets | Environment sensitivity; THF is not the measured Sonogashira amine solvent |
| PySCF representative calculations | See quantum study | P(iPr)3 free/PdL; Ni(dppe)Cl2 singlet/triplet | New DFT calculations; method and convergence recorded per job |
| tmQM archive, investigated only | 57 Ni/Pd P-containing candidates in downloaded optimized benchmark | Archive charge/spin conventions retained | Geometry/electronic archive, not reaction measurements; not pooled into predictive scoring |

Lu structure donors have CN1 or CN2 by explicit P mapping. The eligible published
Pd–P distances range 2.09256–2.12833 Å for PdL and 2.21667–2.41206 Å for the
selected donor in PdL2. No single universal metal–P distance is imposed. Ni has
two P donors belonging to one dppe ligand and two chloride donors, CN4.
Reconstructed crystal Ni–P distances are 2.13458 Å (C150), 2.13402 Å (C293), and
2.14789/2.15066 Å (A150); Ni–Cl distances are 2.19875–2.20538 Å. These distances
were checked independently against deposited bond tables within 0.002 Å.

## Provenance and unresolved fields

The Lu supplement prints the geometry level as **B3LYP/def-TVZPD**, with LANL2DZ
for Pd, using ORCA 4.0.1.2. The apparent basis-name typo is preserved, not silently
reinterpreted as a known basis. The ESP single-point discussion uses
ZORA-def2-TZVP; it must not be substituted for the optimization basis. Dispersion,
solvent and explicit charge/multiplicity input files for those published
geometries were not independently recovered. Neutral singlet assignments in the
new jobs are disclosed model assumptions. No vibrational minimum certificate was
provided by the recovered geometry files.
[Published study and supplement](https://doi.org/10.1039/D2SC00174H)

The source file order differs between free, mono-Pd and bis-Pd sets. Organic
graph isomorphism and donor correspondence establish the join; filename order is
not used. Explicit hydrogens and atom labels are retained. P(sBu)3 is excluded
from primary scoring because its unspecified stereoisomer identity is inconsistent
between representations (RRR versus RSS/SSR assignments). The other 16 ligands
pass the encoded stereochemical comparison. Passing an encoded check does not
resolve stereochemistry that the source never specified.

The three Ni CIFs come from the [Crystallography Open Database](https://www.crystallography.net/cod/2012029.html)
and correspond to [Davison et al.](https://doi.org/10.1107/S0108270101003961).
Unit-cell transformations, symmetry operators and atom labels are retained.
Hydrogen positions are calculated riding positions; an unusual ligand C–C bond
and crystal packing limit isolated-molecule interpretation. No associated
quantitative catalytic response was verified, so these structures test geometry
and method sensitivity only.

## Experimental observations

[experimental_observations.json](results/experimental_observations.json) preserves
410 workbook observations: 340 in source set 1 and 70 in set 2. There are 17
ligands and 29 unique aryl substrates. The primary matched intersection excludes
20 P(sBu)3 observations, leaving 390 observations/16 ligands. Three structural
subclasses are used: neither Cy nor Ad, cyclohexyl-containing and adamantyl-containing,
with adamantyl taking precedence. The frozen analysis key `acyclic` names the first
group operationally; it includes benzyl-substituted phosphines and does **not**
mean that every atom lies in an acyclic graph. No assignments or scores are changed
by this terminology clarification. They are narrow subclasses of this phosphine series,
not evidence of transfer to all phosphine families.

The original 2008 supplement was independently recovered from the
[publisher](https://www.wiley-vch.de/contents/jc_2111/2008/f701418_s.pdf).
Its 340 table cells were compared by explicit substrate and ligand names. **339
agree; one does not:** m-fluorobromobenzene/P(tBu)3 is 3.853 in the original table
and 3.833 in the later workbook (`Lu2022:r13:c30`). The original rendered page
confirms the discrepancy. Neither source is overwritten. The frozen 390-row
analysis is supplemented by 389-row conflict-excluded and 319-row original-verified
analyses. The original caption's `[1000/h^-1]` scale is retained without inventing
a unit conversion; regression uses ln of the reported rate scale.

The original experiment reports diisopropylamine solvent, 80 °C, and a
Na2PdCl4/CuI/phosphonium starting mixture in 4:3:4 ratio. A precursor mixture does
not establish the coordination state during turnover. The 2007 source underlying
set 2 is identified by [DOI 10.1039/B616608C](https://doi.org/10.1039/B616608C);
its original numerical supplement was not recovered. Accordingly, the published
set1→set2 test is a secondary, already exposed transfer experiment, and the
319-row analysis has the strongest original-table verification.

## External retrieval attempts

The Matsuoka 2023 study was revisited through the publisher, Europe PMC search,
Hokkaido's repository and its ChemRxiv DOI. Publisher/ChemRxiv retrieval returned
403 responses; the repository record points back to the publisher rather than
providing the required supplement. Search-visible article text confirms the
study, but does not establish a complete ligand-to-response-to-coordinate join.
No guessed mapping was scored. These outcomes were also already exposed in the
previous campaign. There is **no genuinely untouched external experimental test**.
[Matsuoka et al.](https://doi.org/10.1039/D3OB00398A)

All HTTP statuses, content types, byte counts, URLs and hashes—including failed
HTML responses saved under PDF-like filenames—are preserved in `sources/*.receipt.json`.
A successful HTTP request alone is not treated as verified scientific data.
