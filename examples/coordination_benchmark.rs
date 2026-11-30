//! Diagnostic workload; native timing and instrumented allocations are separate builds.
#[cfg(feature = "profiling")]
#[global_allocator]
static ALLOCATOR: steric_x::profiling::TrackingAllocator = steric_x::profiling::TrackingAllocator;
use std::{fs, hint::black_box, time::Instant};
use steric_x::featurization::{
    FeatureRequest, FeatureWeighting, aggregate_features, extract, extract_batch,
};
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<_> = std::env::args().collect();
    if args.len() != 5 {
        return Err("usage: coordination_benchmark MODE REQUEST_JSON ITERATIONS THREADS".into());
    }
    let mode = &args[1];
    let mut request: FeatureRequest = serde_json::from_str(&fs::read_to_string(&args[2])?)?;
    let count: usize = args[3].parse()?;
    let threads: usize = args[4].parse()?;
    if count == 0 || threads == 0 {
        return Err("positive iterations/threads required".into());
    }
    request.certified = None;
    request.profile_radii.clear();
    if mode == "certified" {
        request.certified = Some(steric_x::geometry::CertifiedVolumeOptions {
            absolute_tolerance: 0.5,
            max_cells: 12000,
        });
    }
    if mode == "geometry" || mode == "certified" {
        request.electronic = None;
    }
    let pool = rayon::ThreadPoolBuilder::new()
        .num_threads(threads)
        .build()?;
    let population = vec![extract(&request)?, extract(&request)?];
    let batch = vec![request.clone(); 32];
    let run = || -> Result<(), String> {
        match mode.as_str() {
            "xyz" => {
                black_box(steric_x::geometry::parse_xyz(&request.xyz).map_err(|e| e.to_string())?);
            }
            "electronic" => {
                black_box(
                    request
                        .electronic
                        .as_ref()
                        .ok_or("missing electronic input")?
                        .parse()?,
                );
            }
            "combined" | "geometry" | "certified" => {
                black_box(extract(&request)?);
            }
            "aggregation" => {
                black_box(aggregate_features(
                    &population,
                    "identical geometry benchmark; not independent conformers",
                    &FeatureWeighting::None,
                )?);
            }
            "batch" => {
                let rows = extract_batch(&batch);
                if rows.iter().any(Result::is_err) {
                    return Err("failed batch".into());
                }
                black_box(rows);
            }
            _ => return Err("unknown mode".into()),
        }
        Ok(())
    };
    pool.install(run)?;
    #[cfg(feature = "profiling")]
    let before = steric_x::profiling::allocation_snapshot();
    let started = Instant::now();
    pool.install(|| -> Result<(), String> {
        for _ in 0..count {
            run()?;
        }
        Ok(())
    })?;
    let elapsed = started.elapsed().as_secs_f64();
    #[cfg(feature = "profiling")]
    let allocations = {
        let after = steric_x::profiling::allocation_snapshot();
        serde_json::json!({
        "allocation_calls":after.allocation_calls-before.allocation_calls,"reallocation_calls":after.reallocation_calls-before.reallocation_calls,
        "requested_bytes":after.requested_bytes-before.requested_bytes,"process_peak_live_requested_bytes":after.peak_live_requested_bytes,
        "failed_allocation_calls":after.failed_allocation_calls-before.failed_allocation_calls})
    };
    #[cfg(not(feature = "profiling"))]
    let allocations = serde_json::Value::Null;
    let calculations = count * if mode == "batch" { 32 } else { 1 };
    println!(
        "{}",
        serde_json::json!({"mode":mode,"iterations":count,"threads":threads,"calculations":calculations,"seconds":elapsed,"calculations_per_second":calculations as f64/elapsed,"allocations":allocations,
        "scope":"warmed Rust workload excluding request decoding and final JSON encoding; no quantum solver; diagnostic unless paired quiet-window receipt exists"})
    );
    Ok(())
}
