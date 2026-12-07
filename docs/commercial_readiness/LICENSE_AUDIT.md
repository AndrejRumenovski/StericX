# Licensing, ownership and distribution audit

Reviewed 2026-12-07. **No licensing terms have been changed. No package has been
published or distributed by this campaign.** The production dependency graph is
compatible with pursuing a local commercial evaluation, subject to its notices
and a qualified legal review. Ownership, imported datasets and rights to future
proprietary licensing are not established merely by a passing dependency scan.
External distribution remains blocked until those questions and the specific
artifact's contents are reviewed and the owner authorizes distribution.

## Existing StericX rights and contributor history

Root and Python manifests declare **MIT OR Apache-2.0**, with unchanged license
texts in both locations. Root texts entered Git in `5a8a1e3f` on 2026-07-27.
The pre-campaign freeze and `git log --all -- LICENSE-MIT LICENSE-APACHE` preserve
the history; a present license file does not prove that every earlier imported
asset had permission. No separate signed assignment or contributor agreement
was located in the tracked project.

At the source reviewed for this audit, `git shortlog -sne --all` reports the name
Andrej Rumenovski under two email aliases (241 and 1 commits). These are Git
attributions, not proof of sole copyright ownership, employment/institutional
rights, authority to license, or absence of contributions outside Git. The MIT
copyright notice names Andrej Rumenovski. Owner/legal confirmation of the chain
of title is required before claiming exclusive proprietary rights.

[MIT](https://opensource.org/license/mit) permits commercial use and distribution
subject to retaining its copyright/permission notice.
[Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) includes notice and
modification requirements and an express patent grant with termination conditions.
The project's `OR` expression offers alternative terms; it does not erase the
licenses of dependencies or datasets. This campaign makes no claim that rights
already granted in released open-source versions can be revoked retroactively.

Paid support, integration services and enterprise packaging can be investigated
under the current licenses. Future proprietary or additional licensing requires
ownership/permission review; it cannot remove third-party notices or make old
permissively licensed code exclusive. No EULA, restrictive license, online
enforcement or patent-clearance claim is introduced here.

## Rust and native Python dependency inventory

[`dependency_licenses.json`](results/dependency_licenses.json) is the component
ledger: each package's exact version, declared expression, repository, registry,
license/notice paths, byte counts and SHA-256 hashes. It covers **51 unique
external package/version pairs**, including optional/build/all-target packages:
43 in the root graph and 35 in the Python graph. These counts differ from
platform-selected runtime graphs and from the normal wheel's SBOM. The previous
ledger is preserved in `results/security/dependency_licenses_before.json`.

`collect_licenses.py` copies cached upstream license/notice texts unchanged into
root/Python `THIRD_PARTY_NOTICES.txt`; this is attribution preservation, not a new
license declaration. The normal wheel includes StericX's license texts, the
notices and its generated CycloneDX SBOM. It contains no quantum solver, research
dataset, benchmark archive or optional NumPy/RDKit/Pandas wheel.

| Declared family in this graph | Component examples / treatment | Obligations and unresolved scope |
|---|---|---|
| MIT OR Apache-2.0, including reversed spelling | serde, serde_json, Rayon, glam, PyO3 and most supporting crates | Retain original copyright/license notices; honor the chosen branch. Apache patent/NOTICE requirements apply if using that branch. No copyleft source-disclosure requirement identified under these options. |
| MIT; MIT/Unlicense alternatives | `heck`, `zmij`, `csv`, `csv-core`, `memchr` | Preserve the MIT option's notices; a slash-form metadata expression is not a substitute for reading the actual included texts. |
| Zlib OR Apache-2.0 OR MIT | bytemuck / derive, optional research support | Available permissive choices; bundled notices preserve all upstream texts. Do not remove solely because multiple licenses are listed. |
| Apache-2.0 OR BSL-1.0 | `ryu` | Apache is admitted by the policy. Preserve original license choices and notices; no invented relicensing. |
| (MIT OR Apache-2.0) AND Unicode-3.0 | `unicode-ident` | Unicode data notice is additional, not an alternative to the code license. Included Unicode/license texts must remain with redistributed components. |
| Apache-2.0 WITH LLVM-exception | `target-lexicon` in Python build dependencies | Preserve the specific exception text as well as Apache terms. Do not flatten the expression to plain Apache in a future SBOM. |
| Rust standard library/compiler/runtime | Linked runtime support outside Cargo.lock | Toolchain licensing/third-party notices need inclusion review for each distribution artifact. The Cargo ledger alone is not a complete operating-system or toolchain SBOM. |

The all-feature cargo-deny license/source checks pass the explicit campaign
allowlist. Duplicate `syn` versions reflect upstream derive dependencies, not an
unknown dependency source. See [SECURITY_AUDIT.md](SECURITY_AUDIT.md). No package
was removed just because of a license label.

On the tested Linux host, `ldd` identifies `libgcc_s.so.1`, `libm.so.6`, `libc.so.6`
and the dynamic loader for both the CLI and Python extension. These shared
libraries are supplied by the host, not copied into the current wheel. A future
container, static binary or offline operating-system image needs a separate
runtime distribution review; do not infer its compliance from this wheel audit.

## Optional Python and external software

The normal Python package has **no mandatory Python package dependencies**.
`tables`, `rdkit`, `test` and `notebook` are optional; root `stericx-tools` is a
separate research project. Exact installed metadata and license-file hashes for
the original/patched 27-package research environments and the 11-package fresh
optional test environment are under `results/security/*python_environment.json`.
Declared top-level terms include:

| Components | Declared terms / practical boundary |
|---|---|
| NumPy, SciPy, Pandas, scikit-learn, RDKit and several numerical utilities | Predominantly BSD-style licenses; NumPy metadata includes additional MIT/Zlib/0BSD/CC0 components. Their binary wheels can bundle BLAS, Fortran and other third-party libraries. Do not treat the top-level license as a complete bundled-binary audit. |
| Requests, packaging, dateutil, tzdata, fire | Apache/BSD alternatives or combinations as recorded for each exact version; preserve all applicable attribution. |
| Matplotlib | PSF/BSD-style upstream terms; its fonts/assets and binary dependencies need their own notices if bundled. |
| Pillow | MIT-CMU; image codec libraries may have separate terms. |
| certifi | MPL-2.0 certificate bundle; investigate covered-file/source obligations if redistributed or modified. It is only in research/acquisition environments here. |
| Morfeus-ml | MIT metadata in the installed reference environment; reference execution is distinct from bundling its code. |
| pytest and supporting test/development packages | MIT/BSD/Apache as individually recorded; not normal runtime dependencies. |
| DBSTEP reference and its neon Cube example | Captured MIT notice names Guilian Luchini and Robert Paton / Paton Lab. The example notice is preserved in Python test/example data and density validation archives. It is excluded from the normal wheel and proposed synthetic evaluation inputs. |
| xTB, CREST, PySCF, ORCA and other external solvers | StericX parses supplied results; no solver binary is bundled in the production wheel. Local use and redistribution are different permissions. Customers must obtain/comply with their selected solver's exact terms. No commercial ORCA or other solver redistribution permission is inferred. |
| Valgrind, compilers, fuzz and audit tools | Local development/validation tools only. Their own licenses remain applicable; their executables are excluded from customer evaluation artifacts. |

Optional dependencies were inventoried, not silently included or relicensed.
An offline bundle that later adds their wheels must include the full applicable
binary notices and resolve any covered-source/exception obligations first.

## Research inputs, constants, source adaptations and assets

The baseline manifest covers every tracked file; source inspection searched
license/copyright/adaptation comments, source URLs and scientific references.
No separately credited third-party Rust source block was identified in production
modules. This is not a plagiarism detector or proof that all code is original.
Reference algorithms and formulas were consulted in earlier campaigns; review
source history and any author-supplied derivation/assistance records for ownership.
Do not infer permission to copy code from permission to implement a mathematical
definition.

| Component / location | Provenance and rights finding | Distribution decision |
|---|---|---|
| Bondi-style/Cordero radii; physical constants in `src/geometry/xyz.rs` and `src/ensemble/population.rs` | Small explicit numeric tables and cited scientific constants, not a copied publication or broad database. Definitions/citations recorded in SCIENTIFIC_SPECIFICATION. Audit does not establish a patent or database-rights opinion. | Keep values and attribution; no publisher figures, articles or full tables added to the evaluation package. |
| Synthetic analytical cases and generated rational oracle | Programmatically generated geometric data and campaign-written generator; no external molecular dataset used | Suitable local evaluation fixture source under the existing project terms, subject to project ownership review. |
| `tests/data/topology/*.sdf`, Kraken structures and `data/ligand_db/` | MolSSI/Kraken source geometries and derived descriptors with frozen provenance; no blanket commercial redistribution permission established | Exclude from commercial evaluation/distribution. Preserve locally with scientific disagreement evidence. |
| Ni-hDA author CSV, source models and experimental-validation bundles | Captured author tree had no LICENSE; corrected SI metadata says CC BY-NC 4.0. Raw/generated/derived assets have distinct provenance | Exclude; permission/derivation review needed. Never apply StericX's MIT/Apache label to this collection. |
| Sonogashira rates, other primary SI and historical published reaction panels | Publisher/author material; local access and a scientific citation do not grant redistribution permission | Retain local evidence; exclude original and potentially restricted derived matrices pending review. Numerical conclusions can be documented with attribution without shipping the source dataset. |
| `data/quantum`, generated conformers and experimental force-field calculations | Generated outputs plus source-derived molecular identities/coordinates; provenance files record upstream inputs and solver configuration | Generation alone does not settle underlying dataset/solver rights. Exclude from customer bundle until individually cleared. |
| 2026 ORD C–N candidate Parquet | Exact LFS hash verified; captured repository license CC BY-SA 4.0, separate paper/deposition/source scope still requires review | Local follow-up candidate only; excluded. Attribution/share-alike is not a noncommercial prohibition, but applicability and downstream obligations must be established. |
| Frozen reference sources, benchmark archives and CPython revision-policy license | Mixed original tool licenses, imported evidence and locally generated results; CPython and DBSTEP notices retained | Do not ship repository-wide archives as a product. Review individual artifacts if future distribution is proposed. |
| Documentation plots, screenshots, molecular illustrations and unrelated `docs/media/` | Mixed provenance; `docs/media/` is unrelated user material and was not modified or treated as owned campaign content | Exclude from evaluation bundle. Use campaign-authored text and synthetic numerical outputs only. |

[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) restricts commercial
uses; an exception or separate permission must be assessed before using covered
material commercially. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
allows commercial sharing subject to attribution/share-alike and other terms.
Neither license clears unrelated third-party content automatically. The precise
coverage of source-derived/generated molecular data needs qualified legal review.

The current Cargo source-package list contains **188 files**, including topology
SDFs and research regression fixtures. Its exact list is retained at
[`source_crate_file_list.txt`](results/security/source_crate_file_list.txt).
Therefore the existing generic `.crate`/Python source-distribution workflow is
**not cleared for commercial redistribution**. The normal wheel's smaller
allowlisted contents avoid those datasets; its technical packaging validation
does not resolve the project's chain of title.

## Concrete legal-review questions and release boundary

1. Confirm who owns/controls the StericX source, including employer/institutional
   interests, any outside contributions and pre-license imports. Confirm authority
   for any future additional/proprietary terms; retain already granted rights.
2. Confirm the actual notice/patent obligations for the exact native artifacts,
   Rust runtime and any bundled OS/Python/solver components. Do not advertise
   freedom to operate; no comprehensive patent search was performed.
3. Clear each imported dataset, structure, generated derivative and documentation
   asset if it is ever proposed for distribution. Missing or noncommercial rights
   block those assets; publicly accessible URLs are not permission receipts.
4. Review a concrete package allowlist, existing license texts, third-party
   notices, SBOM and synthetic-input provenance before authorizing external use.
   A repository archive is not an acceptable substitute for a reviewed package.
5. Any commercial agreement, warranties, support obligations or proprietary
   licensing proposal requires the owner's decision and qualified legal review.

Native library, Python wheel, CLI and on-premises deployment remain technically
plausible distribution forms. Commercial demand, enforceable proprietary rights
and legal clearance remain separate unverified conditions. This campaign prepares
local candidates only and grants no additional rights to any recipient.
