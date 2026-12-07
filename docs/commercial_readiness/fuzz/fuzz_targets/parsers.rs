#![no_main]
use libfuzzer_sys::fuzz_target;
use steric_x::{
    density::{DensityDeclaration, DensityField, DensityGrid, DensityUnit},
    electronic::{
        CalculationProvenance,
        parsers::{XtbArtifacts, parse_pyscf_export, parse_xtb_6_4, parse_xtb_wbo},
    },
    ensemble::Ensemble,
    geometry::{parse_sdf_with_topology, parse_xyz},
};

fuzz_target!(|data: &[u8]| {
    let Ok(text) = std::str::from_utf8(data) else {
        return;
    };
    let _ = parse_xyz(text);
    let _ = parse_sdf_with_topology(text);
    let _ = Ensemble::from_xyz_str(text, "synthetic_fuzz_input");
    let _ = parse_pyscf_export(text);
    let _ = parse_xtb_wbo(text, 3);
    let _ = parse_xtb_6_4(
        XtbArtifacts {
            json: text,
            stdout: "convergence criteria satisfied",
            stderr: "normal termination of xtb",
            exit_code: 0,
            wbo: None,
        },
        CalculationProvenance {
            program: "xTB".into(),
            version: "6.4.0".into(),
            method: "GFN2-xTB".into(),
            basis: "GFN2 minimal valence".into(),
            ecp: "GFN2 effective core".into(),
            dispersion: "D4".into(),
            solvent: "none".into(),
            formal_charge: 0,
            multiplicity: 1,
            molecular_identity: "synthetic_water_mapping".into(),
            geometry_sha256: "0".repeat(64),
            source: "synthetic fuzz provenance; not chemical validation".into(),
        },
        vec![8, 1, 1],
        vec!["a0".into(), "a1".into(), "a2".into()],
    );
    let _ = DensityGrid::from_cube_str(
        "synthetic_fuzz",
        text,
        DensityDeclaration {
            field: DensityField::TotalElectronDensity,
            unit: DensityUnit::ElectronsPerBohrCubed,
            provenance: "synthetic parser fuzzing".into(),
        },
    );
});
