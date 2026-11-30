use glam::Vec3;
use steric_x::coordination::*;
use steric_x::geometry::{
    Atom, BuriedVolumeCalculator, BuriedVolumeConfig, CertifiedVolumeOptions, Molecule,
};

// Analytical balls only, not a claim of a stable Pd compound.
fn fixture() -> (Molecule, ComplexDefinition) {
    let molecule = Molecule {
        atoms: [
            ("Pd", [0., 0., 0.]),
            ("P", [0., 0., 2.]),
            ("P", [0., 0., -2.]),
            ("Cl", [2., 0., 0.]),
            ("Cl", [-2., 0., 0.]),
        ]
        .into_iter()
        .map(|(el, p)| {
            let mut a = Atom::new(el, Vec3::from_array(p));
            a.vdw_radius = if el == "Pd" { 10. } else { 0.5 };
            a
        })
        .collect(),
    };
    let definition = ComplexDefinition {
        identity: "analytical square".into(),
        metal_index: 0,
        metal_element: "Pd".into(),
        formal_charge: 0,
        multiplicity: 1,
        oxidation_state: Some(2),
        electronic_state_provenance: "synthetic declaration, no electronic calculation".into(),
        coordination_geometry: "square planar".into(),
        origin: StructureOrigin::Hypothetical,
        provenance: "analytical test balls".into(),
        ligands: (1..5)
            .map(|i| LigandDefinition {
                identity: format!("ball {i}"),
                instance: format!("L{i}"),
                role: if i < 3 {
                    LigandRole::Investigated
                } else {
                    LigandRole::Ancillary
                },
                atom_indices: vec![i],
                donor_indices: vec![i],
            })
            .collect(),
    };
    (molecule, definition)
}

#[test]
fn explicit_distances_angles_and_bite_membership() {
    let (m, mut d) = fixture();
    let g = MetalComplex::new(&m, &d).unwrap().geometry();
    assert_eq!(g.coordination_number, 4);
    assert_eq!(g.angles.len(), 6);
    assert!(g.distances.iter().all(|d| d.distance_angstrom == 2.));
    assert_eq!(g.square_planar_angle_rms_degrees, Some(0.));
    assert!(g.angles.iter().all(|a| !a.is_bite_angle));
    let second = d.ligands.remove(1);
    d.ligands[0].atom_indices.extend(second.atom_indices);
    d.ligands[0].donor_indices.extend(second.donor_indices);
    let g = MetalComplex::new(&m, &d).unwrap().geometry();
    let bite: Vec<_> = g.angles.iter().filter(|a| a.is_bite_angle).collect();
    assert_eq!(bite.len(), 1);
    assert_eq!(bite[0].degrees, 180.);
}

#[test]
fn selection_excludes_metal_and_separates_roles() {
    let (m, d) = fixture();
    let c = MetalComplex::new(&m, &d).unwrap();
    assert_eq!(
        c.select(&AtomSelection::AllInvestigated).unwrap(),
        vec![1, 2]
    );
    assert_eq!(c.select(&AtomSelection::Ancillary).unwrap(), vec![3, 4]);
    assert_eq!(
        c.select(&AtomSelection::AllNonMetal).unwrap(),
        vec![1, 2, 3, 4]
    );
    assert!(
        c.select(&AtomSelection::Explicit {
            include: vec![0, 1],
            exclude: vec![0]
        })
        .is_err()
    );
    assert!(
        c.select(&AtomSelection::Explicit {
            include: vec![1, 1],
            exclude: vec![]
        })
        .is_err()
    );
    assert!(
        c.select(&AtomSelection::Explicit {
            include: vec![1],
            exclude: vec![2]
        })
        .is_err()
    );
    assert!(
        c.select(&AtomSelection::Ligands {
            instances: vec!["unknown".into()]
        })
        .is_err()
    );
    assert_eq!(
        c.select(&AtomSelection::Explicit {
            include: vec![4, 2, 1],
            exclude: vec![2]
        })
        .unwrap(),
        vec![1, 4]
    );
}

#[test]
fn certificates_enclose_independent_disjoint_ball_volumes() {
    let (m, d) = fixture();
    let c = MetalComplex::new(&m, &d).unwrap();
    let selected = c
        .prepare(
            &AtomSelection::AllNonMetal,
            &MetalFrame {
                donor_index: 1,
                plane_index: 3,
            },
        )
        .unwrap();
    let cert = selected
        .certified_regions(
            3.,
            1.,
            false,
            CertifiedVolumeOptions {
                absolute_tolerance: 0.02,
                max_cells: 262144,
            },
        )
        .unwrap();
    let expected = 4. * (4. * std::f64::consts::PI * 0.5_f64.powi(3) / 3.);
    assert!(cert.target_met);
    assert!(
        cert.total.lower_bound_angstrom3 <= expected
            && cert.total.upper_bound_angstrom3 >= expected
    );
    let grid = selected
        .finite_grid(BuriedVolumeConfig {
            sphere_radius: 3.,
            density: 0.0001,
            radii_scale: 1.,
            ..Default::default()
        })
        .unwrap();
    assert!((f64::from(grid.buried_volume) - expected).abs() < 0.15);
    // The ten-angstrom metal ball would fill the entire sphere if included.
    assert!(grid.buried_volume < 3.);
    let ligand = c
        .prepare(
            &AtomSelection::Ligands {
                instances: vec!["L1".into()],
            },
            &MetalFrame {
                donor_index: 1,
                plane_index: 3,
            },
        )
        .unwrap();
    let s = ligand.sterimol().unwrap();
    assert_eq!(s.l, 2.5);
    assert_eq!(s.b5, 0.5);
    assert!((s.b1 - 0.5).abs() < 1e-6);
    let empty = c
        .prepare(
            &AtomSelection::Explicit {
                include: vec![],
                exclude: vec![],
            },
            &MetalFrame {
                donor_index: 1,
                plane_index: 3,
            },
        )
        .unwrap();
    assert_eq!(
        empty.finite_grid(Default::default()).unwrap().buried_volume,
        0.
    );
    assert!(empty.sterimol().is_err());
}

#[test]
fn invalid_declarations_and_frames_fail_without_panicking() {
    let (m, d) = fixture();
    for variant in 0..8 {
        let mut broken = d.clone();
        match variant {
            0 => broken.metal_index = 90,
            1 => broken.metal_element = "Ni".into(),
            2 => broken.multiplicity = 0,
            3 => broken.ligands[0].atom_indices = vec![0],
            4 => broken.ligands[0].donor_indices = vec![2],
            5 => {
                broken.ligands.pop();
            }
            6 => broken.electronic_state_provenance.clear(),
            _ => broken.ligands[0].instance = "L2".into(),
        };
        assert!(MetalComplex::new(&m, &broken).is_err());
    }
    let c = MetalComplex::new(&m, &d).unwrap();
    for frame in [
        MetalFrame {
            donor_index: 99,
            plane_index: 3,
        },
        MetalFrame {
            donor_index: 1,
            plane_index: 99,
        },
        MetalFrame {
            donor_index: 1,
            plane_index: 2,
        },
        MetalFrame {
            donor_index: 1,
            plane_index: 0,
        },
    ] {
        assert!(c.prepare(&AtomSelection::AllNonMetal, &frame).is_err());
    }
    assert!(
        BuriedVolumeCalculator::compute_explicit_frame(
            &m,
            &m,
            99,
            3,
            Vec3::ZERO,
            Default::default()
        )
        .is_err()
    );
}

#[test]
fn rotation_and_translation_preserve_explicit_frame_values() {
    let (m, d) = fixture();
    let mut rotated = m.clone();
    for a in &mut rotated.atoms {
        let p = a.position;
        a.position = Vec3::new(p.z + 8., p.x - 4., p.y + 16.);
    }
    let frame = MetalFrame {
        donor_index: 1,
        plane_index: 3,
    };
    let a = MetalComplex::new(&m, &d)
        .unwrap()
        .prepare(&AtomSelection::AllNonMetal, &frame)
        .unwrap();
    let b = MetalComplex::new(&rotated, &d)
        .unwrap()
        .prepare(&AtomSelection::AllNonMetal, &frame)
        .unwrap();
    let a = a.finite_grid(Default::default()).unwrap();
    let b = b.finite_grid(Default::default()).unwrap();
    assert_eq!(a.buried_volume, b.buried_volume);
    assert_eq!(a.octants, b.octants);
}
