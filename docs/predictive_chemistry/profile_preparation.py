"""Measure preparation stages separately, preserving frozen scientific inputs."""
import json,sys
from pathlib import Path
from common import BASE,DOC,ROOT,run_logged,write_json,sha


def main():
    out=BASE/'preparation_profile_v1';out.mkdir(exist_ok=False)
    work=out/'workspace';work.mkdir()
    for name in ['sources','structure_audit_v2']:(work/name).symlink_to(BASE/name,target_is_directory=True)
    stages={
        'ingestion':"from ingest import *; rows=phoss_rows()+nchem_rows(nchem_structures()); assert rows==json.loads((BASE/'ingestion_v2/observations.json').read_text()); print(len(rows))",
        'identity':"from prepare_structures import *; expected=json.loads((BASE/'structure_audit_v2/audit.json').read_text()); wb=source_workbook(); actual=[audit(r['ligand_id'],wb) for r in expected]; assert actual==expected; print(len(actual))",
        'conformer_generation':f"import generate_conformers as g; from pathlib import Path; g.BASE=Path({str(work)!r}); g.main()",
        'feature_table':f"from features import main; import sys; sys.argv=['features','--input',{str(BASE/'native_complete_v2/stdout.txt')!r},'--out',{str(work/'features')!r}]; main()",
    }
    receipts=[]
    for name,body in stages.items():
        cmd=[sys.executable,'-c',f"import sys,json; sys.path.insert(0,{str(DOC)!r}); "+body]
        r=run_logged(cmd,out/name,timeout=1800,env={'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1'})
        receipts.append(dict(stage=name,**r));write_json(out/'summary.json',dict(complete=False,runs=receipts))
        assert r.get('returncode')==0,name
    old=BASE/'generated_new_v2';new=work/'generated_new_v2'
    geometries=list(old.glob('*/*.sdf'))
    assert all(sha(p)==sha(new/p.relative_to(old)) for p in geometries)
    a=json.loads((old/'records.json').read_text());b=json.loads((new/'records.json').read_text())
    assert [r.get('energy_kcal_mol') for r in a['records']]==[r.get('energy_kcal_mol') for r in b['records']]
    write_json(out/'summary.json',dict(complete=True,runs=receipts,generated_geometries_exact=len(geometries),generated_energies_exact=True,
        scope='Ordinary shared-machine load. Separate processes; child CPU time and per-process peak RSS; no performance superiority claim.'))


if __name__=='__main__':main()
