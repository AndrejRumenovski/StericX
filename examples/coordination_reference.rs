//! Export authoritative represented geometry for independent external comparisons.
use std::io::{self, BufRead, Write};
use steric_x::coordination::MetalComplex;
use steric_x::featurization::{FeatureRequest, GeometryDefinition};
use steric_x::geometry::*;
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut out = io::BufWriter::new(io::stdout().lock());
    for line in io::stdin().lock().lines() {
        let request: FeatureRequest = serde_json::from_str(&line?)?;
        let mol = parse_xyz(&request.xyz)?;
        let (center, donor, indices, legacy) = match &request.definition {
            GeometryDefinition::FreeLigand {
                donor_index,
                neighbors,
                ..
            } => {
                let center = coordination_center_with_neighbors(
                    &mol,
                    *donor_index,
                    *neighbors,
                    request.config,
                )?;
                let legacy = BuriedVolumeCalculator::compute_with_neighbors(
                    &mol,
                    *donor_index,
                    *neighbors,
                    request.config,
                )?;
                (
                    center,
                    *donor_index,
                    (0..mol.atoms.len()).collect::<Vec<_>>(),
                    Some(legacy),
                )
            }
            GeometryDefinition::MetalComplex {
                definition,
                selection,
                frame,
            } => {
                let complex = MetalComplex::new(&mol, definition)?;
                (
                    mol.atoms[definition.metal_index].position,
                    frame.donor_index,
                    complex.select(selection)?,
                    None,
                )
            }
        };
        let selected = Molecule {
            atoms: indices.iter().map(|&i| mol.atoms[i].clone()).collect(),
        };
        let local = indices
            .iter()
            .position(|&i| i == donor)
            .ok_or("reference Sterimol needs selected donor")?;
        let raw = SterimolCalculator::compute_with_dummy(&selected, local, center)?;
        let continuous =
            SterimolCalculator::compute_continuous_with_dummy(&selected, local, center)?;
        let result = serde_json::json!({"identity":request.identity,"center":center.to_array(),"donor_local":local,"original_indices":indices,
            "atoms":selected.atoms.iter().map(|a|serde_json::json!({"element":a.element,"position":a.position.to_array(),"radius":a.vdw_radius})).collect::<Vec<_>>(),
            "raw_sterimol":raw,"continuous_sterimol":continuous,"legacy_three_plane_buried_volume":legacy,
            "conventional_coordination_L_plus_0p40":raw.l+0.40f32,"config":request.config});
        serde_json::to_writer(&mut out, &result)?;
        writeln!(out)?;
    }
    Ok(())
}
