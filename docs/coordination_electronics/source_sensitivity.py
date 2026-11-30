"""Disclosed post-audit exclusions, with no response correction or retuning budget change."""
from pathlib import Path
import json
from common import BASE,write_json,utc,sha
from modeling import prepare,evaluate

def main():
    out=BASE/'source_sensitivity_v1';out.mkdir(exist_ok=False)
    conflicts=json.loads((BASE/'evidence_audit_v2/original_rates.json').read_text())['differences'];ids={r['observation_id'] for r in conflicts}
    obs,panels,ligands=prepare()
    write_json(out/'prefit_lock.json',dict(utc=utc(),excluded_ids=sorted(ids),reason='Original 2008 table p4 m-F/P(tBu)3 =3.853; 2022 workbook=3.833; visually verified; unresolved source conflict',
        primary_unchanged='390 observations retained as frozen retrospective analysis; no favorable replacement',analyses=['389 source workbook observations without disputed cell','319 original-verified source1 observations'],controller_sha256=sha(Path(__file__))))
    summary=[]
    for lane,rows in [('conflict_excluded',[r for r in obs if r['observation_id'] not in ids]),('original_verified',[r for r in obs if r['source_set']==1 and r['observation_id'] not in ids])]:
        write_json(out/(lane+'_dataset.json'),rows);summary+=evaluate(rows,panels,ligands,'ridge','family',lane,out)
    write_json(out/'summary.json',summary)

if __name__=='__main__':main()
