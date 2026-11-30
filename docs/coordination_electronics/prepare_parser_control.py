"""Build identical final harness with only the old WBO parser for paired timing."""
import io,tarfile,subprocess,shutil
from common import ROOT,BASE,run,sha,write_json

def main():
    out=BASE/'parser_control_build_v2';out.mkdir(exist_ok=False);source=out/'source';source.mkdir()
    archive=subprocess.check_output(['git','archive','HEAD','src','examples','tests','Cargo.toml','Cargo.lock'],cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(archive)) as t:t.extractall(source,filter='data')
    # Current harness and library match the final tree; isolate the pre-change
    # parser, avoiding attribution to a harmless earlier Clippy harness edit.
    path=source/'src/electronic/parsers/mod.rs';path.write_bytes(subprocess.check_output(['git','show','7c03a392:src/electronic/parsers/mod.rs'],cwd=ROOT))
    changed=[str(p.relative_to(source)) for p in (source/'src').rglob('*.rs') if sha(p)!=sha(ROOT/p.relative_to(source))]
    assert changed==['src/electronic/parsers/mod.rs'],changed
    # An isolated target avoids stale artifacts from equal-version archived crates.
    # The first shared-target attempt failed compilation and remains preserved.
    receipt=run(['cargo','build','--locked','--offline','--release','--example','coordination_benchmark','-j','2'],out/'process',timeout=600,cwd=source,env={'CARGO_TARGET_DIR':str(out/'target')});assert receipt.get('returncode')==0
    binary=out/'benchmark';shutil.copyfile(out/'target/release/examples/coordination_benchmark',binary);binary.chmod(0o755)
    write_json(out/'receipt.json',dict(only_library_source_difference=changed,baseline_parser_sha256=sha(path),final_parser_sha256=sha(ROOT/'src/electronic/parsers/mod.rs'),identical_harness_sha256=sha(source/'examples/coordination_benchmark.rs'),binary_sha256=sha(binary),build=receipt))

if __name__=='__main__':main()
