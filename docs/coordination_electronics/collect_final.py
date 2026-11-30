"""Collect completed late-stage evidence without overwriting earlier collections."""
import argparse,csv,json,shutil
from pathlib import Path
from common import ROOT,BASE,DOC,write_json,sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--quantum',type=Path,required=True);p.add_argument('--electronic-validation',type=Path,required=True);p.add_argument('--benchmark',type=Path,required=True);a=p.parse_args();out=DOC/'results'
    copies={
        'quantum.json':a.quantum/'audit.json','spin_sensitivity.json':a.quantum/'spin_sensitivity.json','solvent_sensitivity.json':a.quantum/'solvent_sensitivity.json',
        'quantum_receipt.json':a.quantum/'receipt.json','electronic_exports.json':a.electronic_validation/'audit.json','electronic_export_receipt.json':a.electronic_validation/'receipt.json',
        'preparation_profile.json':BASE/'preparation_profile_v1/results.json',
        'benchmark_analysis.json':a.benchmark/'analysis.json',
    }
    for name,source in copies.items():
        target=out/name;assert not target.exists(),target;shutil.copyfile(source,target)
    journal=json.loads((a.benchmark/'journal.json').read_text())
    write_json(out/'benchmark_summary.json',{k:v for k,v in journal.items() if k!='attempts'})
    with (out/'model_metrics_complete.csv').open('x') as f:
        keys=['analysis','lane','split','estimator','panel','n','mae','rmse','r2','bias','coverage','accepted_mae','known_family_coverage'];w=csv.DictWriter(f,keys);w.writeheader()
        for analysis in ['models','ensemble','source_sensitivity','axis_controls','scaffold_sensitivity']:
            for r in json.loads((out/(analysis+'.json')).read_text()):
                w.writerow({**{k:r.get(k) for k in keys if k not in ['analysis','n','mae','rmse','r2','bias','accepted_mae']},'analysis':analysis,**r['metrics'],'accepted_mae':r['accepted_metrics']['mae']})
    write_json(out/'final_collection_receipt.json',dict(controller_sha256=sha(Path(__file__)),inputs={str(p):sha(p) for p in copies.values()},benchmark_journal_sha256=sha(a.benchmark/'journal.json'),scope='late quantum/benchmark collection; initial collection unchanged; complete CSV adds declared scaffold sensitivity'))

if __name__=='__main__':main()
