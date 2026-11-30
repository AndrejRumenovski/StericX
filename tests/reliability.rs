use steric_x::reliability::{DomainPoint, FeatureDomainModel};
fn points() -> Vec<DomainPoint> {
    [[-1., -1.], [-1., 1.], [1., -1.], [1., 1.]]
        .into_iter()
        .enumerate()
        .map(|(i, x)| DomainPoint {
            identity: i.to_string(),
            family: "known".into(),
            values: x.to_vec(),
        })
        .collect()
}
#[test]
fn independent_identity_covariance_witness() {
    let model = FeatureDomainModel::fit(vec!["x".into(), "y".into()], &points(), 1., 0.95).unwrap();
    let q = model.assess(&[3., 0.], "new").unwrap();
    assert!((q.nearest_standardized_distance - 5f64.sqrt()).abs() < 1e-14);
    assert!((q.mahalanobis_distance - 3.).abs() < 1e-14);
    assert!((q.regularized_leverage_proxy - 3.25).abs() < 1e-14);
    assert_eq!(q.range_violations, vec!["x"]);
    assert!(q.novel_family && q.numerical_abstention);
    let inside = model.assess(&[0., 0.], "known").unwrap();
    assert!(!inside.numerical_abstention && !inside.novel_family);
}
#[test]
fn repeated_observations_do_not_calibrate_again_or_leak_candidates() {
    let mut rows = points();
    let model = FeatureDomainModel::fit(vec!["x".into(), "y".into()], &rows, 0.1, 0.95).unwrap();
    let snapshot = serde_json::to_value(&model).unwrap();
    rows.extend(points());
    let repeated = FeatureDomainModel::fit(vec!["x".into(), "y".into()], &rows, 0.1, 0.95).unwrap();
    assert_eq!(snapshot, serde_json::to_value(repeated).unwrap());
    model.assess(&[100000., -200000.], "new").unwrap();
    assert_eq!(snapshot, serde_json::to_value(&model).unwrap());
    rows[4].values[0] = 2.;
    assert!(FeatureDomainModel::fit(vec!["x".into(), "y".into()], &rows, 0.1, 0.95).is_err());
}
#[test]
fn collinearity_constants_and_missingness_are_explicit() {
    let rows: Vec<_> = (0..4)
        .map(|i| DomainPoint {
            identity: i.to_string(),
            family: "known".into(),
            values: vec![i as f64, 2. * i as f64, 3.],
        })
        .collect();
    let m = FeatureDomainModel::fit(
        vec!["x".into(), "2x".into(), "constant".into()],
        &rows,
        0.1,
        0.95,
    )
    .unwrap();
    assert_eq!(
        m.assess(&[1., 2., 4.], "known").unwrap().range_violations,
        vec!["constant"]
    );
    assert!(m.assess(&[1., f64::NAN, 3.], "known").is_err());
    assert!(m.assess(&[1.], "known").is_err());
    assert!(m.assess(&[f64::MAX, -f64::MAX, 3.], "known").is_err());
    assert!(FeatureDomainModel::fit(vec!["x".into()], &rows[..1], 0.1, 0.95).is_err());
}
