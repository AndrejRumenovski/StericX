use steric_x::electronic::{parsers::*, *};

fn water() -> ElectronicResult {
    parse_pyscf_export(include_str!("data/electronic/water_pyscf.json")).unwrap()
}

#[test]
fn real_pyscf_export_has_consistent_atoms_and_properties() {
    let r = water();
    let d = r.descriptors().unwrap();
    assert_eq!(r.atomic_numbers, vec![8, 1, 1]);
    assert_eq!(r.represented_electrons, 10);
    assert!(d.frontier[0].gap_ev.unwrap() > 0.);
    assert!(
        (d.dipole_magnitude_debye.unwrap() - 0.7090469981779672 * ATOMIC_DIPOLE_TO_DEBYE).abs()
            < 1e-12
    );
    assert!(d.isotropic_polarizability_angstrom3.unwrap() > 0.);
    assert!(d.esp_min_hartree_per_e.unwrap() < d.esp_max_hartree_per_e.unwrap());
    assert_eq!(r.atomic_charge(0, ChargeScheme::Natural).unwrap(), None);
    assert_eq!(r.atomic_charge(99, ChargeScheme::Mulliken).unwrap(), None);
}

#[test]
fn native_xtb_output_preserves_units_and_mapped_wbo() {
    let mut p = water().provenance;
    p.program = "xTB".into();
    p.version = "6.4.0 (d4b70c2)".into();
    p.method = "GFN2-xTB".into();
    p.basis = "GFN2 parameterized valence basis".into();
    let r = parse_xtb_6_4(
        XtbArtifacts {
            json: include_str!("data/electronic/water_xtb.json"),
            stdout: include_str!("data/electronic/water_xtb.stdout"),
            stderr: include_str!("data/electronic/water_xtb.stderr"),
            exit_code: 0,
            wbo: Some(include_str!("data/electronic/water_xtb.wbo")),
        },
        p,
        vec![8, 1, 1],
        vec!["O".into(), "H1".into(), "H2".into()],
    )
    .unwrap();
    let d = r.descriptors().unwrap();
    assert_eq!(r.total_energy, -5.06577460);
    assert_eq!(r.energy_unit, EnergyUnit::Hartree);
    assert_eq!(r.orbital_energy_unit, EnergyUnit::ElectronVolt);
    assert_eq!(d.frontier[0].homo_ev, Some(-12.15012691));
    assert_eq!(d.frontier[0].lumo_ev, Some(4.17645017));
    assert!((d.frontier[0].gap_ev.unwrap() - 16.32657708).abs() < 1e-12);
    assert_eq!(
        r.atomic_charge(0, ChargeScheme::Gfn2XtbAtomic).unwrap(),
        Some(-0.57833316)
    );
    assert_eq!(r.bond_orders.as_ref().unwrap().entries[0].atoms, [0, 1]);
    assert!((d.dipole_magnitude_debye.unwrap() - 2.073).abs() < 0.0005); // independent printed Debye value
}

#[test]
fn independent_unit_and_tensor_witnesses() {
    // Decimal references from 2022 CODATA SI constants, not the implementation.
    assert!((EnergyUnit::Hartree.to_ev(2.) - 54.422772491962).abs() < 1e-13);
    assert!((ATOMIC_DIPOLE_TO_DEBYE - 2.541746471473254).abs() < 1e-12);
    let mut r = water();
    r.polarizability = Some(Polarizability {
        tensor: [[1., 0., 0.], [0., 2., 0.], [0., 0., 3.]],
        unit: PolarizabilityUnit::AngstromCubed,
        calculation: "analytical diagonal tensor".into(),
    });
    r.dipole = Some(Dipole {
        vector: [3., 4., 0.],
        unit: DipoleUnit::Debye,
        origin_angstrom: [0.; 3],
        convention: "analytical total vector".into(),
    });
    let d = r.descriptors().unwrap();
    assert_eq!(d.dipole_magnitude_debye, Some(5.));
    assert_eq!(d.isotropic_polarizability_angstrom3, Some(2.));
    assert!((d.anisotropy_polarizability_angstrom3.unwrap() - 3_f64.sqrt()).abs() < 1e-14);
    r.polarizability.as_mut().unwrap().tensor[0][1] = 1.;
    assert!(r.descriptors().is_err());
}

#[test]
fn unrestricted_actual_oh_has_distinct_spin_channels() {
    let r = parse_pyscf_export(include_str!("data/electronic/oh_pyscf.json")).unwrap();
    assert_eq!(r.provenance.multiplicity, 2);
    assert_eq!(
        r.orbital_representation,
        OrbitalRepresentation::Unrestricted
    );
    let d = r.descriptors().unwrap();
    assert_eq!(d.frontier.len(), 2);
    assert_eq!(d.frontier[0].channel, SpinChannel::Alpha);
    assert_eq!(d.frontier[1].channel, SpinChannel::Beta);
    assert_ne!(d.frontier[0].homo_ev, d.frontier[1].homo_ev);
    let ne: Vec<f64> = r
        .orbitals
        .iter()
        .map(|o| o.occupations.iter().sum())
        .collect();
    assert_eq!(ne, vec![5., 4.]);
}

#[test]
fn spatial_open_shell_and_fractional_occupations_are_explicit() {
    let mut r = water();
    r.atomic_numbers = vec![1];
    r.atom_labels = vec!["H".into()];
    r.represented_electrons = 1;
    r.provenance.multiplicity = 2;
    r.orbital_representation = OrbitalRepresentation::SpinUnresolved;
    r.charges.clear();
    r.dipole = None;
    r.electrostatic_potential = None;
    r.orbital_energy_unit = EnergyUnit::ElectronVolt;
    r.orbitals = vec![Orbitals {
        channel: SpinChannel::Spatial,
        energies: vec![0.2, -0.5],
        occupations: vec![0., 1.],
    }];
    let d = r.descriptors().unwrap();
    assert_eq!(d.frontier[0].homo_ev, Some(-0.5));
    assert_eq!(d.frontier[0].highest_singly_occupied_ev, Some(-0.5));
    assert_eq!(d.frontier[0].lumo_ev, Some(0.2));
    assert!(!d.warnings.is_empty());
    r.orbitals[0].occupations = vec![0.1, 0.9];
    let f = &r.descriptors().unwrap().frontier[0];
    assert!(f.gap_ev.is_none() && f.unavailable_reason.is_some());
}

#[test]
fn no_fabrication_from_incomplete_or_failed_calculations() {
    for variant in 0..12 {
        let mut r = water();
        match variant {
            0 => r.converged = false,
            1 => r.orbitals[0].occupations.pop().map(|_| ()).unwrap(),
            2 => r.charges[0].values_e[0] += 0.1,
            3 => r.atom_labels[1] = r.atom_labels[0].clone(),
            4 => r.provenance.multiplicity = 2,
            5 => r.provenance.method.clear(),
            6 => r.orbitals[0].energies[0] = f64::NAN,
            7 => r.represented_electrons = 8,
            8 => r.provenance.geometry_sha256 = "missing".into(),
            9 => r.reported_gap_ev = Some(999.),
            10 => r.orbitals[0].occupations[0] = -1.,
            _ => r.schema_version = 99,
        };
        assert!(r.descriptors().is_err(), "variant {variant}");
    }
    assert!(parse_pyscf_export("{}").is_err());
    assert!(parse_pyscf_export("not json").is_err());
    assert!(parse_xtb_wbo("0 2 0.5", 3).is_err());
    assert!(parse_xtb_wbo("1 2 0.5\n2 1 0.6", 3).is_err());
    assert!(parse_xtb_wbo("1 4 0.5", 3).is_err());
    assert!(parse_xtb_wbo("1 2 NaN", 3).is_err());
    assert!(parse_xtb_wbo("1 2", 3).is_err());
    let p = water().provenance;
    let failed = parse_xtb_6_4(
        XtbArtifacts {
            json: "{}",
            stdout: "",
            stderr: "",
            exit_code: 1,
            wbo: None,
        },
        p,
        vec![1],
        vec!["H".into()],
    )
    .unwrap_err();
    assert_eq!(failed.code, "not_converged");
}
