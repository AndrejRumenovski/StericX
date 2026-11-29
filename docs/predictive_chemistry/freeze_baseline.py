"""Freeze the complete tracked index, production sources and historical evidence."""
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
                or p in ('Cargo.toml', 'Cargo.lock')
                or p.startswith(('docs/experimental_validation/', 'docs/occupancy_precision/',
                                 'docs/ultimate_engine/')) and p.endswith(('.md', '.json', '.csv', '.py', '.rs'))]
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT).decode().strip()
    with (out / 'production_source.tar').open('xb') as stream:
        subprocess.run(['git', 'archive', head, 'src', 'tests', 'examples', 'Cargo.toml',
                        'Cargo.lock', 'python'], cwd=ROOT, stdout=stream, check=True)
    historical = sorted((ROOT / '.stericx/ultimate_engine/baseline_observations').glob('*/stdout.jsonl'))
    manifest = dict(created_utc=utc(), commit=head, tracked_files=len(paths),
                    initial_status=subprocess.check_output(['git', 'status', '--short'], cwd=ROOT).decode(),
                    tracked_index_sha256=sha(out / 'tracked_index.z'),
                    source_archive_sha256=sha(out / 'production_source.tar'),
                    files={p:dict(sha256=sha(ROOT/p), bytes=(ROOT/p).stat().st_size) for p in selected},
                    historical={str(p.relative_to(ROOT)):dict(sha256=sha(p), bytes=p.stat().st_size,
                               rows=sum(1 for _ in p.open('rb'))) for p in historical},
                    python=sys.version, platform=platform.platform(),
                    packages={d.metadata['Name']:d.version for d in importlib.metadata.distributions()})
    write_json(out / 'manifest.json', manifest, exclusive=True)
    write_json(DOC / 'baseline_manifest.json', manifest, exclusive=True)
    print(json.dumps(dict(commit=head, files=len(selected), historical_lanes=len(historical),
                         historical_rows=sum(v['rows'] for v in manifest['historical'].values()))))


if __name__ == '__main__':
    main()
