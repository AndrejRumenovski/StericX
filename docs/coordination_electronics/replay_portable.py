"""Verify every archive member and replay integrated Rust extraction without QC."""
import argparse,hashlib,json,subprocess,tarfile
from pathlib import Path
from common import ROOT,write_json,sha

def scientific(value):
    if isinstance(value,dict):return {k:scientific(v) for k,v in value.items() if not k.endswith('_seconds')}
    if isinstance(value,list):return [scientific(v) for v in value]
    return value

def main():
    p=argparse.ArgumentParser();p.add_argument('--bundle',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(exist_ok=False)
    prefix='.stericx/coordination_electronics/features_optimized_parser_v1/'
    with tarfile.open(a.bundle) as archive:
        manifest=json.load(archive.extractfile('CONTENTS_SHA256.json'))
        for r in manifest:assert hashlib.file_digest(archive.extractfile(r['path']),'sha256').hexdigest()==r['sha256'],r['path']
        payload=archive.extractfile(prefix+'requests.jsonl').read()
        expected=[json.loads(line) for line in archive.extractfile(prefix+'results.jsonl').read().splitlines()]
        quantum='.stericx/coordination_electronics/quantum_summary_v1/'
        requests=json.load(archive.extractfile(quantum+'requests.json'))
        payload+=(''.join(json.dumps(r)+'\n' for r in requests)).encode()
        expected+=json.load(archive.extractfile(quantum+'results.json'))
    binary=ROOT/'target/release/examples/coordination_features'
    r=subprocess.run([str(binary)],input=payload,capture_output=True,check=True)
    (a.output/'stdout.jsonl').write_bytes(r.stdout);(a.output/'stderr.txt').write_bytes(r.stderr)
    actual=[json.loads(line) for line in r.stdout.splitlines()]
    assert scientific(actual)==scientific(expected)
    write_json(a.output/'receipt.json',dict(bundle_sha256=sha(a.bundle),verified_archive_files=len(manifest),replayed_rows=len(actual),scientific_values_exact=True,scope='80 GFN2 integrated rows plus five representative DFT requests, including the deliberately rejected original response',excluded_fields='keys ending _seconds only',binary_sha256=sha(binary),controller_sha256=sha(Path(__file__))))
    print((a.output/'receipt.json').read_text())

if __name__=='__main__':main()
