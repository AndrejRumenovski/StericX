# Numerical assurance

The current commercial campaign adds independent references and seeded properties,
reruns regional/profile validation against freshly built observers, and preserves
all original failures. No descriptor kernel, scientific constant, reference
fixture or requested tolerance was changed to obtain these results.

## Fresh checks

| Check | Result and scope |
|---|---|
| Historical source-bound replay | 128,021/128,021 outputs exact in thirteen lanes, zero differences; includes errors and serialized float bits. This is regression evidence, not independent physical validation. |
| New rational sphere oracle | 256 cases × three certified total-volume APIs = 768 enclosures; all contain independently generated rational-reference intervals. |
| Seeded many-ball properties | 64 five-ball cases; exact atom permutation, duplicate and representable-translation bound identity; rotated slicing intervals overlap; physical nonnegative/sphere-volume bounds and status consistency pass. |
| Continuous Sterimol properties | 64 eight-atom cases; exact dyadic rigid motions plus remapped atom ordering preserve L/B1/B5 within 1e−12 Å. The finite 361-direction B1 satisfies its stated sampling bound with a separately declared 2e−6 Å arithmetic allowance. |
| New regional reflection cases | Four off-center spheres and their Z reflections; cap/eighth/quarter analytical enclosures and correct octant relabeling pass. |
| Existing scientific integration tests | 72 tests across sixteen selected suites pass, including new tests, certified modes, geometry remediation, density, coordination, electronic parsers, ensembles and profiles. |
| Fresh independent regional oracle | 1,248/1,248 integral enclosures in 96 cases; four unchanged stringent targets remain unmet. |
| Fresh independent radius profiles | 936/936 independent analytical integrals; 24 profiles/120 requested radii, standalone certificate identity, duplicate reuse and work accounting pass; no unmet target in this matrix. Molecular total-overlap checks are consistency, not exact molecular truth. |
| Historical geometric-specialization targets | All eighteen original requests meet their unchanged targets and enclose their original references. |

Receipts: [exact replay](results/historical_exact.json),
[new test run](results/numerical_assurance_initial.json),
[scientific test selection](results/numerical_assurance_suite.json),
[fresh observer build](results/numerical_observer_build.json),
[regions](results/independent_regions_summary.json),
[profiles](results/independent_profiles_summary.json),
[limits](results/numerical_limits.json).
The complete Rust/Python and installation results are reported separately;
these seventy-two integration tests are not the complete test denominator.

## Independence and mathematical domain

[generate_numerical_oracle.py](generate_numerical_oracle.py) does not execute or
read StericX results. It integrates π(r²−z²) over each spherical cap using exact
Python rational arithmetic and constructs a rational enclosure of π using
128-term alternating arctangent series in Machin's identity. Directed conversion
produces binary64 lower/upper references. This differs from the native lens
formula and interval implementation. The committed fixture records the generator
hash and exact rational π endpoints. Tests require the production interval to
contain **both** reference endpoints, not merely a small decimal residual.

The 256 fixtures cover identical/contained/disjoint spheres, internal/external
tangency, near tangency on both sides, asymmetric clipping, two-ball unions,
144 seeded rational cases, axis permutations and scale factors 2⁻⁶⁰⁰, 2⁻³⁵⁹,
2⁻³⁰⁰, 2⁻⁴⁰, 1, 2⁴⁰, 2³⁰⁰. Tiny scales are arithmetic witnesses, not molecular
claims. Zero-volume contacts and positive volumes below binary64's minimum
remain distinct; a [0,min-subnormal] bound does not mean exact zero.

[tests/numerical_assurance.rs](../../tests/numerical_assurance.rs) uses a fixed
LCG for geometry properties with exact dyadic coordinates. No external random
test-framework dependency was added. This is a finite seeded property suite,
not exhaustive proof, coverage-guided fuzzing or universal rotational accuracy.
The test also checks estimate containment, error-distance bounds, finite/nonnegative
bounds and equivalence of `target_met` to tolerance satisfaction.

The existing regional controller independently integrates rational quadratic
cross-section envelopes split at regional planes, then multiplies by a rational
π interval; its percentages cancel π algebraically. It is unchanged from the
original campaign. The fresh input SHA matches the historical matrix exactly.
The radius controller additionally compares each profile certificate against
standalone calls and checks that increasing fixed-center radius never creates
a contradiction with continuous volume monotonicity. It does not assert that
percentage is monotone or that arbitrary point estimates must be ordered.

## Stringent regional requests: work versus accuracy

The same radius-2 integration sphere contains three unit spheres on Z at
−0.5, +0.25 and +0.5. The independent total is enclosed by
[7.215845626214056, 7.2158456262140565] Å³. Every total/quadrant/octant bound
contains its analytical reference in all following runs:

| Requested error, Å³ | Cell budget | Actual cells | Total absolute bound, Å³ | Target met |
|---:|---:|---:|---:|---|
| 1e−8 | 4 | 4 | 16.7552 | No |
| 1e−8 | 32 | 32 | 5.01775 | No |
| 1e−8 | 1,024 | 1,024 | 0.508787 | No |
| 1e−8 | 16,384 | 16,384 | 0.0407491 | No |
| 1e−8 | 65,536 | 65,536 | 0.00821137 | No |
| 1e−8 | 262,144 | 262,144 | 0.00143203 | No |
| 1e−8 | 1,048,576 | 1,048,576 | 0.000273483 | No |
| 0.05 | 262,144 | 13,864 | 0.0499957 | Yes |
| 0.01 | 262,144 | 54,974 | 0.00999984 | Yes |
| 0.001 | 262,144 | 262,144 | 0.00143203 | No |

The last three are separately labeled tolerance sensitivities, not replacements
for failed 1e−8 requests. Projected boundary/topology uncertainty limits refinement;
an approximately correct point estimate cannot replace the conservative bound.
The million-cell run took about 1.20 s on the ordinary shared host; that single
diagnostic is not a controlled performance claim. No unrealistic target is added
to product defaults and no special case is introduced merely to make this table
pass. Callers requiring tighter certificates must budget or reject the result.

The eighteen older total failures are a separate denominator, covering repeated
triangle-free union and extreme-underflow configurations. The already accepted
geometric specialization resolves those with exact proofs and preserves the
original method as fallback. [Historical failure analysis](../experimental_validation/NUMERICAL_FAILURE_ANALYSIS.md)
retains the original 0/18 and intermediate 14/18 outcomes. Fresh success is 18/18;
it does not erase these four regional failures or prove arbitrary tolerances.

## Existing adversarial and independent evidence retained

- Analytical single/disjoint/identical/contained/overlapping/tangent and clipped
  spheres; multi-sphere unions and explicit fallback when triple overlaps cannot
  be excluded. General pairwise inclusion–exclusion is not assumed exact.
- Prior 167 reference enclosures, 6,000 exact-rational predicates, 6,005 exact
  addition witnesses and 100,000 positive-interval specialization cases; raw
  receipts remain in the occupancy/experimental campaigns. The new suite does
  not relabel these historical counts as fresh independent cases.
- The 39-case continuous Sterimol high-precision angular oracle and complete
  molecular-reference outliers; high precision alone is not a formal mpmath
  rounding certificate. Source-coordinate rounding remains outside the bound.
- Degenerate/near-collinear axes, planar sign ambiguity, extreme coordinate
  scaling, nonfinite inputs, bad indices, graph/atom mapping errors and unknown
  radius limitations in existing regression suites. A supplied graph may still
  be chemically wrong even if its index schema is valid.
- Explicit budget exhaustion, invalid zero/nonfinite tolerance, zero work,
  underflow/overflow and f32 representability errors. Low-level helper preconditions
  and realistic resource limits must still be respected.
- New parser-count and atomic-file regressions protect reliability; they are
  not scientific accuracy evidence and are recorded in the security audit.

## Reproduction

```sh
cargo test --locked --offline --no-default-features --test numerical_assurance
python3 docs/commercial_readiness/generate_numerical_oracle.py /tmp/stericx-sphere-oracle.json
cmp tests/fixtures/commercial_sphere_oracle.json /tmp/stericx-sphere-oracle.json
cargo build --locked --offline --release \
  --manifest-path docs/experimental_validation/observer/Cargo.toml \
  --target-dir .stericx/commercial_readiness/numerical_observer \
  --bin regions --bin profiles --bin geometric
```

The generator uses exclusive creation; choose a fresh output path. Recorded
commands for `validate_regions.py`, `validate_profiles.py` and
`recheck_numerical_limits.py` are in their process receipts. Restore the historical
input files for profile/limit reproduction; these data are local evidence and
not automatically cleared for commercial redistribution. Controllers refuse
existing run directories; use isolated checkouts/fresh destinations. Binary,
controller, input and output hashes bind each result. Timing fields legitimately
change across reruns; scientific fields must not.

Supported assurance is bounded to the numerical model, formats and tested
platforms in the specification. It is not physical certification, a proof of all
floating-point programs, an assurance for arbitrary compiler flags, or a guarantee
that every work budget satisfies its requested tolerance.
