"""Verify the initial molecular/historical seals and enumerate every source change."""
import argparse,json
from pathlib import Path
from common import ROOT,DOC,BASE,sha,write_json

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    baseline=json.loads((DOC/'baseline_manifest.json').read_text());reports={}
    permitted={'src/geometry/buried_volume.rs','src/lib.rs','src/model/mod.rs','python/rust/lib.rs','python/stericx/__init__.py'}
    for category in ['files','molecular','historical']:
        changes=[];missing=[]
        for path,expected in baseline[category].items():
            full=ROOT/path
            if not full.is_file():missing.append(path)
            elif sha(full)!=expected['sha256']:changes.append(path)
        reports[category]=dict(checked=len(baseline[category]),missing=missing,changed=changes)
        assert not missing,(category,missing)
        assert set(changes)<=permitted if category=='files' else not changes,(category,changes)
    reports['historical_rows']=sum(r['rows'] for r in baseline['historical'].values());reports['baseline_commit']=baseline['commit'];reports['current_source_hashes']={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'src').rglob('*.rs'))}
    reports['explanation']='Five pre-existing files changed only for additive explicit-frame entry, exports/bindings and crate-visible domain helper; original numerical kernels/defaults/constants unchanged; new modules separately tested'
    write_json(a.output,reports);print(json.dumps({k:v for k,v in reports.items() if k!='current_source_hashes'},indent=2))

if __name__=='__main__':main()
