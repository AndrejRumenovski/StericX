//! JSONL adapter for the Rust APIs; one result/error per independent request.
use std::io::{self, BufRead, Write};
use steric_x::featurization::{FeatureRequest, extract};
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    for line in io::stdin().lock().lines() {
        let line = line?;
        let result = serde_json::from_str::<FeatureRequest>(&line)
            .map_err(|e| e.to_string())
            .and_then(|r| extract(&r));
        // Widen f32 through Value for the same exact Python representation as bindings.
        serde_json::to_writer(&mut out, &serde_json::to_value(result)?)?;
        writeln!(out)?;
    }
    Ok(())
}
