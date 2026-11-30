"""Rebuild the previously admitted three-radius comparison against current Rust."""
import argparse,re,shutil,subprocess,tomllib
from pathlib import Path
from common import ROOT,BASE,sha,run,write_json

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False)
    shutil.copyfile(Path(__file__),out/'controller.py')
    original=ROOT/'.stericx/occupancy_precision/competitive_radius_build/adapter'
    adapter=out/'adapter';shutil.copytree(original,adapter,ignore=shutil.ignore_patterns('target'))
    manifest=adapter/'Cargo.toml';s=manifest.read_text();s,n=re.subn(r'steric_x = \{ path = "[^"]+" \}',f'steric_x = {{ path = "{ROOT}" }}',s);assert n==1;manifest.write_text(s)
    sources={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'src').rglob('*.rs'))}
    write_json(out/'lock.json',dict(scope='Unchanged historical radius_workflow harness and copied untimed predicate observer, linked to current production crate; no production edits',production_sources=sources,original_adapter={str(p.relative_to(original)):sha(p) for p in sorted(original.rglob('*')) if p.is_file() and 'target' not in p.parts},root_lockfile_sha256=sha(ROOT/'Cargo.lock')))
    shutil.copyfile(ROOT/'Cargo.lock',adapter/'Cargo.lock')
    env={'CARGO_TARGET_DIR':str(out/'target'),'CARGO_BUILD_JOBS':'2'}
    lock=run(['cargo','metadata','--offline','--format-version','1','--manifest-path',str(manifest)],out/'lock_process',env=env,timeout=120);assert lock.get('returncode')==0
    def packages(path):return {(p['name'],p['version'],p.get('checksum')) for p in tomllib.loads(path.read_text())['package']}
    extra=packages(adapter/'Cargo.lock')-packages(ROOT/'Cargo.lock')
    assert extra=={('morfeus-current-observer','0.0.0',None)},extra
    build=run(['cargo','build','--locked','--offline','--release','--manifest-path',str(manifest),'--bin','radius_workflow'],out/'build_process',env=env,timeout=600);assert build.get('returncode')==0
    binary=out/'radius_workflow';shutil.copyfile(out/'target/release/radius_workflow',binary);binary.chmod(0o755)
    assert all(sha(ROOT/p)==h for p,h in sources.items())
    write_json(out/'receipt.json',dict(production_sources_unchanged=True,binary_sha256=sha(binary),adapter_sources={str(p.relative_to(adapter)):sha(p) for p in sorted(adapter.rglob('*')) if p.is_file()},build=build,controller_sha256=sha(Path(__file__))))
    print(binary)

if __name__=='__main__':main()
