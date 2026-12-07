//! Independent references and seeded properties; no production-derived fixtures.
use glam::Vec3;
use serde::Deserialize;
use steric_x::geometry::{
    Atom, AtomicSphere, CertifiedVolumeOptions, ContinuousVolumeMethod, Molecule,
    SterimolCalculator, sphere_union_volume, sphere_union_volume_certified,
    sphere_union_volume_certified_geometric, sphere_union_volume_certified_regions,
};

#[derive(Deserialize)]
struct Oracle {
    cases: Vec<Case>,
}

#[derive(Deserialize)]
struct Case {
    name: String,
    region: AtomicSphere,
    atoms: Vec<AtomicSphere>,
    lower: f64,
    upper: f64,
}

fn options(tolerance: f64, budget: usize) -> CertifiedVolumeOptions {
    CertifiedVolumeOptions {
        absolute_tolerance: tolerance,
        max_cells: budget,
    }
}

#[test]
fn all_certified_total_methods_enclose_independent_rational_cap_oracle() {
    let oracle: Oracle =
        serde_json::from_str(include_str!("fixtures/commercial_sphere_oracle.json")).unwrap();
    assert_eq!(oracle.cases.len(), 256);
    for c in oracle.cases {
        let tolerance = (c.upper * 1e-8).max(f64::from_bits(1));
        let reference = sphere_union_volume(
            c.region,
            &c.atoms,
            ContinuousVolumeMethod::Reference {
                absolute_tolerance: tolerance,
                max_boxes: 31,
            },
        )
        .unwrap();
        assert!(
            reference.lower_bound_angstrom3.unwrap() <= c.lower
                && reference.upper_bound_angstrom3.unwrap() >= c.upper,
            "reference {}: {reference:?}",
            c.name
        );
        for method in [
            sphere_union_volume_certified,
            sphere_union_volume_certified_geometric,
        ] {
            let r = method(c.region, &c.atoms, options(tolerance, 31)).unwrap();
            assert!(
                r.lower_bound_angstrom3 <= c.lower && r.upper_bound_angstrom3 >= c.upper,
                "{}: {r:?}; reference [{}, {}]",
                c.name,
                c.lower,
                c.upper
            );
            assert!(r.lower_bound_angstrom3 >= 0.0 && r.upper_bound_angstrom3.is_finite());
            assert!(
                r.lower_bound_angstrom3 <= r.volume_angstrom3
                    && r.volume_angstrom3 <= r.upper_bound_angstrom3
            );
            assert_eq!(r.target_met, r.absolute_error_bound_angstrom3 <= tolerance);
            assert!((r.volume_angstrom3 - c.lower).abs() <= r.absolute_error_bound_angstrom3);
            assert!((r.volume_angstrom3 - c.upper).abs() <= r.absolute_error_bound_angstrom3);
        }
    }
}

fn sphere(center: [f64; 3], radius: f64) -> AtomicSphere {
    AtomicSphere { center, radius }
}

// A fixed full-period LCG makes the property cases reproducible without adding
// a runtime or test-framework dependency. Coordinates/radii are exact dyadics.
fn draw(state: &mut u64) -> f64 {
    *state = state
        .wrapping_mul(6364136223846793005)
        .wrapping_add(1442695040888963407);
    ((*state >> 32) % 65) as f64 / 16.0 - 2.0
}

#[test]
fn seeded_unions_preserve_permutation_duplicates_translation_and_rotation_enclosure() {
    let mut seed = 20261207;
    for _ in 0..64 {
        let atoms: Vec<_> = (0..5)
            .map(|_| {
                sphere(
                    [draw(&mut seed), draw(&mut seed), draw(&mut seed)],
                    draw(&mut seed).abs() + 0.25,
                )
            })
            .collect();
        let opts = options(1e-8, 127);
        let a = sphere_union_volume_certified(sphere([0.; 3], 3.), &atoms, opts).unwrap();
        let mut reordered = atoms.clone();
        reordered.reverse();
        reordered.push(atoms[0]);
        let b = sphere_union_volume_certified(sphere([0.; 3], 3.), &reordered, opts).unwrap();
        assert_eq!(
            (a.lower_bound_angstrom3, a.upper_bound_angstrom3),
            (b.lower_bound_angstrom3, b.upper_bound_angstrom3)
        );
        let shift = |s: AtomicSphere| sphere(s.center.map(|x| x + 1024.), s.radius);
        let c = sphere_union_volume_certified(
            shift(sphere([0.; 3], 3.)),
            &atoms.iter().copied().map(shift).collect::<Vec<_>>(),
            opts,
        )
        .unwrap();
        assert_eq!(
            (a.lower_bound_angstrom3, a.upper_bound_angstrom3),
            (c.lower_bound_angstrom3, c.upper_bound_angstrom3)
        );
        let rotated: Vec<_> = atoms
            .iter()
            .map(|s| sphere([s.center[1], s.center[2], s.center[0]], s.radius))
            .collect();
        let d = sphere_union_volume_certified(sphere([0.; 3], 3.), &rotated, opts).unwrap();
        // Different slicing directions need not have identical numerical bounds.
        assert!(
            a.lower_bound_angstrom3 <= d.upper_bound_angstrom3
                && d.lower_bound_angstrom3 <= a.upper_bound_angstrom3
        );
        assert!(
            a.lower_bound_angstrom3 >= 0.
                && a.upper_bound_angstrom3 <= 36. * std::f64::consts::PI * (1. + 1e-14)
        );
        assert_eq!(
            a.target_met,
            a.absolute_error_bound_angstrom3 <= opts.absolute_tolerance
        );
    }
}

#[test]
fn continuous_sterimol_preserves_exact_rigid_motion_and_atom_reordering() {
    let mut seed = 991;
    for _ in 0..64 {
        let mut atoms = vec![Atom::new("P", Vec3::ZERO)];
        for _ in 0..7 {
            let mut atom = Atom::new(
                "C",
                Vec3::new(
                    draw(&mut seed) as f32,
                    draw(&mut seed) as f32,
                    draw(&mut seed) as f32,
                ),
            );
            atom.vdw_radius = (draw(&mut seed).abs() + 0.25) as f32;
            atoms.push(atom);
        }
        let molecule = Molecule { atoms };
        let dummy = Vec3::new(0., 0., -2.);
        let a = SterimolCalculator::compute_continuous_with_dummy(&molecule, 0, dummy).unwrap();
        let mut other = molecule.clone();
        other.atoms[1..].reverse();
        let transform = |v: Vec3| Vec3::new(v.y + 1024., v.z + 1024., v.x + 1024.);
        for atom in &mut other.atoms {
            atom.position = transform(atom.position);
        }
        let b =
            SterimolCalculator::compute_continuous_with_dummy(&other, 0, transform(dummy)).unwrap();
        for (x, y) in [(a.l, b.l), (a.b1, b.b1), (a.b5, b.b5)] {
            assert!((x - y).abs() <= 1e-12, "{x} vs {y}");
        }
        // A finite angular scan has a distinct, explicitly bounded discretization.
        let sampled =
            SterimolCalculator::compute_with_dummy_with_sampling(&molecule, 0, dummy, 361).unwrap();
        let rho = molecule
            .atoms
            .iter()
            .map(|a| f64::from(a.position.x).hypot(f64::from(a.position.y)))
            .fold(0.0_f64, f64::max);
        assert!(f64::from(sampled.b1) >= a.b1 - 2e-6);
        assert!(f64::from(sampled.b1) <= a.b1 + rho * std::f64::consts::PI / 360. + 2e-6);
    }
}

#[test]
fn regional_reflection_relabels_octants_and_preserves_analytical_cap_enclosures() {
    let opts = options(0.02, 65536);
    for z in [-0.75, -0.25, 0.25, 0.75] {
        let a = sphere_union_volume_certified_regions(
            sphere([0.; 3], 2.),
            &[sphere([0., 0., z], 1.)],
            opts,
        )
        .unwrap();
        let b = sphere_union_volume_certified_regions(
            sphere([0.; 3], 2.),
            &[sphere([0., 0., -z], 1.)],
            opts,
        )
        .unwrap();
        let h = 1. + z;
        let positive = std::f64::consts::PI * h * h * (1. - h / 3.);
        for i in 0..4 {
            let x = &a.octants[i];
            let y = &b.octants[i + 4];
            assert!(
                x.lower_bound_angstrom3 <= positive / 4.
                    && positive / 4. <= x.upper_bound_angstrom3
            );
            assert!(
                y.lower_bound_angstrom3 <= positive / 4.
                    && positive / 4. <= y.upper_bound_angstrom3
            );
            assert!(
                a.quadrants[i].lower_bound_angstrom3 <= std::f64::consts::PI / 3.
                    && std::f64::consts::PI / 3. <= a.quadrants[i].upper_bound_angstrom3
            );
        }
        let sum_lower: f64 = a.octants.iter().map(|m| m.lower_bound_angstrom3).sum();
        let sum_upper: f64 = a.octants.iter().map(|m| m.upper_bound_angstrom3).sum();
        assert!(
            sum_lower <= 4. * std::f64::consts::PI / 3.
                && sum_upper >= 4. * std::f64::consts::PI / 3.
        );
    }
}
