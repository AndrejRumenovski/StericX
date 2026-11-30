"""Seal final sources, controllers, tests and reports after all report edits."""
import argparse,json,subprocess
from pathlib import Path
from common import ROOT,DOC,write_json,sha,utc

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=DOC/'results/source_manifest.json');args=parser.parse_args()
    files=set()
    for root in ['src','tests','python/rust','python/tests','python/stericx','examples']:
        for p in (ROOT/root).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ['.pyc','.so']:files.add(p)
    for name in ['Cargo.toml','Cargo.lock','python/Cargo.toml','python/Cargo.lock','python/pyproject.toml']:
        p=ROOT/name
        if p.exists():files.add(p)
    files.update(DOC.glob('*.py'));files.update(DOC.glob('*.md'));files.update(DOC.glob('*lock.json'))
    record=dict(utc=utc(),head_before_evidence_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        scope='Exact final production, tests, examples, controllers, reports and lockfile contents; final evidence commit ID obtained from Git history to avoid self-reference',
        files={str(p.relative_to(ROOT)):dict(sha256=sha(p),bytes=p.stat().st_size) for p in sorted(files)})
    write_json(args.output,record);print(json.dumps(dict(files=len(files),head=record['head_before_evidence_commit'])))

if __name__=='__main__':main()
