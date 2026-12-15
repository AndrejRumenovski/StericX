# Deployment boundary

Target the tested Ubuntu 26.04.1 LTS x86-64 workstation, kernel 7.0.0-43-generic, glibc 2.43, Ryzen 5 5600G (6 cores, 12 logical). [Artifact checks](results/package.json) and [build identity](results/native.json) bind this scope. The highest imported GLIBC symbol version observed with readelf on both ELF artifacts is 2.35. The cp311-abi3 manylinux_2_35_x86_64 wheel declares a compatibility boundary. This does not qualify every glibc 2.35+ distribution. Use a new host smoke and scientific replay for any other image.

| Surface | Evidence and obligation |
|---|---|
| Rust | Source edition 2024, Rust 1.85.0 production CLI tests 182, binding check. Rust 1.97.0 release artifacts and 418 all-feature/all-target tests. Locked dependencies, no fast math. No promise of binary ABI stability. |
| Native CPU | Generic x86-64 build, no native-only target flags. Runtime AVX2 and POPCNT checks in [geometry](../../src/geometry/buried_volume.rs) dispatch to prepared masks. Direct scalar versus accelerated bit tests include arbitrary rows, real orientations, adjacent floats, NaN and tails. This CPU has both features. No separate physical scalar-only machine tested. |
| Python | Standard CPython 3.11.15, 3.12.13, 3.13.14 and 3.14.4 offline exercises. Full binding suite on 3.12.13 only. ABI3 baseline 3.11, project metadata excludes 3.15 and later. No free-threaded, alternate interpreter or extension ecosystem guarantee. |
| Linux dependencies | Host dynamic loader, libc, libm, libgcc_s and separately installed Python/installer. Normal wheel has no required third-party Python runtime package. Optional analysis stacks installed separately. |
| Other environments | No current Windows, macOS, ARM, musl, GPU or container runtime exercise. [Earlier cross-checks](../commercial_readiness/PLATFORM_SUPPORT.md) and historical CI cannot establish runtime support for this artifact. |

No new non-Linux build matrix or customer-specific deployment promise. Record exact host, interpreter, flags, worker affinity, versions, fixture and artifact hashes on any pilot.
