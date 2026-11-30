use steric_x::featurization::{ElectronicInput, FeatureRequest, extract, extract_batch};
fn request() -> FeatureRequest {
    serde_json::from_str(include_str!("data/electronic/phosphine_request.json")).unwrap()
}
#[test]
fn actual_quantum_and_geometry_identity_are_bound() {
    let mut r = request();
    let row = extract(&r).unwrap();
    let input = r.electronic.as_ref().unwrap().parse().unwrap();
    let d = input.descriptors().unwrap();
    assert_eq!(
        row.features["electronic.spatial.HOMO"].value,
        d.frontier[0].homo_ev
    );
    assert_eq!(
        row.features["electronic.donor_charge.gfn2_xtb_atomic"].value,
        Some(input.charges[0].values_e[0])
    );
    assert!(
        row.features["electronic.polarizability_isotropic"]
            .value
            .is_none()
    );
    r.xyz.push('\n');
    assert!(extract(&r).unwrap_err().contains("digest"));
    r = request();
    r.identity.push('x');
    assert!(extract(&r).is_err());
    r = request();
    let mut result = input;
    result.atomic_numbers.swap(0, 1);
    r.electronic = Some(ElectronicInput::ValidatedExport {
        result: Box::new(result),
    });
    assert!(extract(&r).is_err());
}
#[test]
fn parallel_batch_retains_order_failures_and_missingness() {
    let mut invalid = request();
    invalid.identity.clear();
    let mut missing = request();
    missing.electronic = None;
    let rows = extract_batch(&[request(), invalid, missing]);
    assert!(rows[0].is_ok() && rows[1].is_err() && rows[2].is_ok());
    assert!(
        !rows[2]
            .as_ref()
            .unwrap()
            .features
            .contains_key("electronic.spatial.HOMO")
    );
    let a = serde_json::to_value(extract(&request()).unwrap()).unwrap();
    let b = serde_json::to_value(rows[0].as_ref().unwrap()).unwrap();
    assert_eq!(a, b);
}

#[test]
fn ensemble_equations_and_incompatible_methods() {
    use steric_x::featurization::{FeatureWeighting, aggregate_features};
    let a = extract(&request()).unwrap();
    let mut b = a.clone();
    b.features.get_mut("steric.L").unwrap().value = a.features["steric.L"].value.map(|x| x + 2.);
    let result = aggregate_features(
        &[a.clone(), b.clone()],
        "analytic two-value reduction witness; not a real conformer set",
        &FeatureWeighting::Supplied {
            weights: vec![1., 3.],
            provenance: "analytic test".into(),
        },
    )
    .unwrap();
    let s = &result.statistics["steric.L"];
    assert!((s.standard_deviation.unwrap() - 1.).abs() < 2e-15);
    assert_eq!(s.range, Some(2.));
    assert_eq!(
        s.weighted_mean,
        a.features["steric.L"].value.map(|x| x + 1.5)
    );
    b.features.get_mut("steric.L").unwrap().value = None;
    let result = aggregate_features(
        &[a.clone(), b.clone()],
        "same witness",
        &FeatureWeighting::None,
    )
    .unwrap();
    assert_eq!(result.statistics["steric.L"].successful_count, 1);
    assert!(result.statistics["steric.L"].mean.is_none());
    b.electronic_result.as_mut().unwrap().provenance.method = "different method".into();
    assert!(aggregate_features(&[a, b], "same witness", &FeatureWeighting::None).is_err());
}
