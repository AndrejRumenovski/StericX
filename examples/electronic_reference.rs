//! Validated canonical exports and derived features, without geometry inference.
use std::io::{self, BufRead, Write};
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut out = io::BufWriter::new(io::stdout().lock());
    for line in io::stdin().lock().lines() {
        let result = steric_x::electronic::parsers::parse_pyscf_export(&line?)
            .and_then(|raw| raw.descriptors().map(|derived| (raw, derived)));
        serde_json::to_writer(&mut out, &result)?;
        writeln!(out)?;
    }
    Ok(())
}
