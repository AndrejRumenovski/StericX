# Molecular identity and stereochemistry audit

The original geometries remain immutable. This audit distinguishes agreement
with an encoded source graph from proof of the absolute configuration of the
experimental ligand. No molecular formula is used as a stereochemical identity
test, and no structure has been promoted to experimentally verified absolute
stereochemistry on the strength of a generated geometry.

The authoritative experimental evidence examined includes the corrected
[Cadge et al. supporting information](https://doi.org/10.1021/jacs.5c18763),
the author-linked molecular library and original
[Kraken computational archive](https://doi.org/10.1021/jacs.1c09718), and the
[PHOSS SI](https://doi.org/10.1021/acscatal.2c01970). The original archive's
`descriptors.xlsx`, DFT_data sheet, contains 1,558 structure rows; it is an
unlabeled descriptor library, not 1,558 experimental observations.

| Ligand | Classification | Evidence and disposition |
|---|---|---|
| 401 | Conflicting | All 15 historical geometries have P handedness opposite to the encoded source. The original workbook and current API give the same source SMILES. PHOSS names an exo PPh, N-tosyl azaphosphabicycloheptane; the corrected experimental drawing does not by itself resolve the source-versus-export assignment. Original and source-constrained generated lanes remain separate. Excluded from the conservative new-data models. |
| 1058 | Conflicting | Eight of 14 historical conformers match encoded P chirality; six do not. Corrected SI prose and Table S3 identify L8 as 1058, whereas Figure S12 labels both L7 and L8 as 1057 despite drawing different substituents. This is an internal identifier conflict, not evidence that the two ligands are identical. No wholesale geometry replacement. |
| 2063 | Conflicting | Historical geometries contain one opposite biaryl-axis sector among 12 states. Source SMILES does not establish the absolute axial configuration. Original, relative-sector-filtered historical diagnostics and newly optimized source-generated states remain distinguishable. |
| 906 | Excluded with justification | Fresh author-linked API retrieval again returns HTTP 500. No corresponding row was found in the original 1,558-row workbook. The experimental drawing supplies partial connectivity evidence but no verified conformer or absolute axial assignment. No geometry or energy is invented. |
| 498, 723, 724, 785, 1057, 2062, 2064, 2067 | Partially verified | Historical graph, formula/protonation, neutral charge, P donor, atom mapping and encoded-center audits remain preserved. Absolute axial/spiro and experimental-sample identity are not established for every structure. The racemic PHOSS 723 record is not mislabeled as an enantiopure selectivity experiment. |
| 330, QPhos | Conflicting; excluded from new models | Source SMILES represents a connected Fe-containing ligand; exported V2000 structures are parsed as disconnected fragments with incomplete haptic coordination. This is a representation/identity-verification failure, not proof that the author's chemical compound is wrong. A free monophosphine mapping rule cannot certify that organometallic graph. |

The corrected Cadge SI crystallography section identifies CCDC 2450969 and
2458370 as products **8a and 9m**, respectively. These are not crystal structures
of ligands 401, 1058, 2063 or 906 and cannot settle their assignments. No
authoritative ligand-specific crystal structure resolving these conflicts was
recovered. Commercial iPr-BIDIME names found during search were insufficient:
even supplier identifiers may leave P stereo unspecified in machine-readable
SMILES. They were not used to replace author structures.

For the new experimental tables, 79 mapped ligand identities and 1,465 exported
conformers were inspected. Seventy-seven ligands pass connectivity, neutral
charge, single-fragment, protonation/formula and encoded-center checks; 330 and
401 fail the conservative admission rule. All passing structures are classified
**partially verified**, because archive/API agreement is not independent proof of
experimental bottle identity or unencoded axial chirality.

An additional distance-based check independently infers covalent connectivity
from all 1,432 non-QPhos Cartesian geometries (RDKit, covalent-radius factor
1.3). Every graph agrees with the encoded SDF bonds; no missing bonds or extra
short contacts were detected. This supports geometrical consistency but does
not certify energies, absolute chirality or catalytic relevance. The wide
original-conformer volume ranges therefore cannot be dismissed simply as atom
permutation errors.

The audit calibrates encoded P handedness using ten independent stereo-constrained
ETKDG embeddings per encoded reference, seed 20261129. Each exported conformer
gets its own source-to-export graph mapping; non-P encoded stereocenters are
also compared. It records donor indices, three neighbors, formal charge,
fragments, formula, ordered graph identity, source hashes and rejection reasons.
The geometries describe free ligands, with a virtual metal used only to define
the descriptor frame; actual catalyst coordination is not inferred.

Among the 1,432 non-QPhos files, 157 required atom permutation before Rust
ensemble aggregation. The derived mapped lane asserts bit-identical Cartesian
coordinates after permutation. Symmetry-equivalent hydrogen mappings do not
assert experimentally distinguishable hydrogen labels. Failed unaligned native
calculations and the initially expensive full-graph QPhos mapping attempt are
retained. These are preparation failures, not modified historical evidence.

Reproduction files are `prepare_structures.py`, `map_atom_order.py`,
`.stericx/predictive_chemistry/structure_audit_v2/audit.json`, and
`mapped_original_v2/mapping.json`. Historical per-conformer stereo evidence stays
in `.stericx/experimental_validation/stereochemistry_v1/audit.json`. Relative
stereo checks after optimization do not resolve absolute configurations missing
from the experimental source.
