"""Preserve the additional comparison and its failures without replacing prior archives."""
import json
from pathlib import Path
from common import ROOT,BASE,DOC,sha,write_json,utc
from archive_campaign import pack

def main():
    files=set()
    for folder in BASE.glob('external_radius_*'):
        for p in folder.rglob('*'):
            if p.is_file() and not {'target','__pycache__'}&set(p.relative_to(folder).parts):files.add(p)
    gate=ROOT/'.stericx/occupancy_precision/competitive_radius_gate'
    files.update(p for p in gate.rglob('*') if p.is_file())
    files.add(ROOT/'.stericx/occupancy_precision/competitive_radius_build/radius_workflow')
    files.add(ROOT/'.stericx/occupancy_precision/final_profile/source/src/geometry/buried_volume.rs')
    original=json.loads((gate/'summary.json').read_text())
    files.update(Path(r['path']) for r in original['rows'])
    for name in ['prepare_external_control.py','external_radius_benchmark.py','archive_performance_supplement.py','COMPLETION_AUDIT.md']:
        files.add(DOC/name)
    files.update(DOC/'results'/name for name in ['external_radius_comparison.json','completion_audit.json'])
    archive=pack(DOC/'results/performance_supplement_v1.tar.gz',sorted(files))
    write_json(DOC/'results/performance_supplement_manifest.json',dict(utc=utc(),archive=archive,base_archive_manifest_sha256=sha(DOC/'results/archive_manifest.json'),
        scope='Additional current-source common-grid comparison, raw trials, rejected preparation attempts, pinned wrapper sources and original independent admission witnesses. Existing scientific/diagnostic archives remain unchanged.',controller_sha256=sha(Path(__file__))))
    print(json.dumps(archive,indent=2))

if __name__=='__main__':main()
