//! Untrusted count fields must not allocate or index beyond the supplied input.
use steric_x::ensemble::Ensemble;
use steric_x::geometry::{parse_sdf, parse_xyz};

#[test]
fn xyz_count_cannot_force_an_allocation_unrelated_to_input_size() {
    for count in [usize::MAX, usize::MAX / 2, 1_000_000_000] {
        let text = format!("{count}\ntruncated\nH 0 0 0\n");
        let error = parse_xyz(&text).unwrap_err().to_string();
        assert_eq!(
            error,
            format!("invalid coordinate data: XYZ declares {count} atoms but ends at atom 1")
        );
    }
}

#[test]
fn sdf_atom_count_cannot_overflow_the_record_boundary() {
    // The accepted whitespace fallback must be as safe as fixed-width counts.
    let text = format!(
        "title\nprogram\ncomment\n   {} 0\nM  END\n$$$$\n",
        usize::MAX
    );
    let error = parse_sdf(&text).unwrap_err().to_string();
    assert!(error.contains("declares"), "{error}");
    assert!(error.contains("truncated"), "{error}");
}

#[test]
fn sdf_bond_count_cannot_overflow_the_record_boundary() {
    let text = format!(
        "title\nprogram\ncomment\n   0 {}\nM  END\n$$$$\n",
        usize::MAX
    );
    let error = parse_sdf(&text).unwrap_err().to_string();
    assert!(error.contains("truncated bond records"), "{error}");
}

#[test]
fn truncated_xyz_count_is_a_record_error_and_preserves_prior_frames() {
    let text = format!("1\nvalid\nH 0 0 0\n{}\ninvalid\nH 0 0 0\n", usize::MAX);
    let ensemble = Ensemble::from_xyz_str(&text, "synthetic").unwrap();
    assert_eq!(ensemble.conformers.len(), 2);
    assert!(ensemble.conformers[0].frame.is_ok());
    assert_eq!(ensemble.conformers[1].index, 1);
    assert!(ensemble.conformers[1].frame.is_err());
    assert!(ensemble.conformers[1].source_geometry.contains("invalid"));
}
