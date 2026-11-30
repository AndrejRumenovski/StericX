"""Freeze before production edits; transitive historical seals remain authoritative."""
import importlib.metadata
import json
import platform
import subprocess
import sys
from common import ROOT, DOC, BASE, sha, utc, write_json


def main():
    out = BASE / 'baseline'
    out.mkdir(parents=True, exist_ok=False)
    index = subprocess.check_output(['git', 'ls-files', '-s', '-z'], cwd=ROOT)
    (out / 'tracked_index.z').write_bytes(index)
    paths = [r.split(b'\t', 1)[1].decode() for r in index.split(b'\0') if r]
    selected = [p for p in paths if p.startswith(('src/', 'tests/', 'python/', 'examples/'))
                or p in ('Cargo.toml', 'Cargo.lock', 'pyproject.toml', 'uv.lock')
                or p.startswith(('docs/predictive_chemistry/', 'docs/experimental_validation/',
                                 'docs/occupancy_precision/', 'docs/ultimate_engine/'))
                and p.endswith(('.md', '.json', '.csv', '.py', '.rs'))]
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT).decode().strip()
    with (out / 'production_source.tar').open('xb') as stream:
        subprocess.run(['git', 'archive', head, 'src', 'tests', 'examples', 'Cargo.toml',
                        'Cargo.lock', 'python'], cwd=ROOT, stdout=stream, check=True)
    historical = sorted((ROOT / '.stericx/ultimate_engine/baseline_observations').glob('*/stdout.jsonl'))
    # Molecular inputs, QC evidence, and datasets, without regenerable build trees.
    molecular = []
    for name in ['predictive_chemistry', 'experimental_validation']:
        for p in (ROOT / '.stericx' / name).rglob('*'):
            if p.is_file() and not {'target', 'source', 'restored', '.git'} & set(p.parts):
                if p.suffix in {'.sdf', '.xyz', '.csv', '.xlsx'}:
                    molecular.append(p)
    def entry(p):
        return dict(sha256=sha(p), bytes=p.stat().st_size)
    commands = {}
    for name, cmd in {'rustc':['rustc','-Vv'], 'cargo':['cargo','-V'],
                      'toolchains':['rustup','toolchain','list'], 'cpu':['lscpu'],
                      'kernel':['uname','-a'], 'xtb':[str(ROOT/'.stericx/tools/xtb-6.4.0/bin/xtb'),'--version']}.items():
        proc = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
        commands[name] = dict(returncode=proc.returncode, stdout=proc.stdout, stderr=proc.stderr)
    manifest = dict(created_utc=utc(), commit=head, tracked_files=len(paths),
        initial_status=subprocess.check_output(['git','status','--short'],cwd=ROOT).decode(),
        tracked_index_sha256=sha(out/'tracked_index.z'), source_archive_sha256=sha(out/'production_source.tar'),
        files={p:entry(ROOT/p) for p in selected},
        molecular={str(p.relative_to(ROOT)):entry(p) for p in sorted(set(molecular))},
        historical={str(p.relative_to(ROOT)):{**entry(p), 'rows':sum(1 for _ in p.open('rb'))} for p in historical},
        python=sys.version, platform=platform.platform(), commands=commands,
        packages={d.metadata['Name']:d.version for d in importlib.metadata.distributions()})
    write_json(out/'manifest.json',manifest)
    write_json(DOC/'baseline_manifest.json',manifest)
    print(json.dumps(dict(commit=head, files=len(selected), molecular_files=len(molecular),
                         historical_rows=sum(v['rows'] for v in manifest['historical'].values()))),flush=True)


if __name__ == '__main__':
    main()
