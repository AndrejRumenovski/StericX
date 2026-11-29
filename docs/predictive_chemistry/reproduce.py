"""Fresh native calculations and all final primary/secondary statistical fits."""
import argparse,json,sys,subprocess
from pathlib import Path
from common import BASE,ROOT,DOC,write_json,run_logged,sha
from modeling import DATASETS


def scientific(value):
    if isinstance(value,dict):return {k:scientific(v) for k,v in value.items() if k not in {'elapsed_seconds','preparation_seconds','seconds','wall_s'}}
    if isinstance(value,list):return [scientific(v) for v in value]
    return value


def jsonl(path):return sorted([json.loads(l) for l in path.read_text().splitlines()],key=lambda r:r['id'])


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--fast',action='store_true');a=p.parse_args()
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    sources=[*sorted((ROOT/'src').rglob('*.rs')),ROOT/'Cargo.toml',ROOT/'Cargo.lock',DOC/'observer/src/main.rs',DOC/'observer/Cargo.toml',DOC/'observer/Cargo.lock',
        *[DOC/n for n in ['reproduce.py','features.py','merge_radius_retry.py','modeling.py','common.py','ingest.py']]]
    source_hashes={str(s.relative_to(ROOT)):sha(s) for s in sources}
    checks=[];runs=[]
    def save(complete=False):write_json(out/'summary.json',dict(complete=complete,checks=checks,runs=runs,source_hashes=source_hashes,fast=a.fast))
    def run(name,cmd):
        receipt=run_logged(cmd,out/name,timeout=7200,env={'RAYON_NUM_THREADS':'3','CARGO_BUILD_JOBS':'2','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1'})
        runs.append(dict(name=name,**receipt));save();assert receipt.get('returncode')==0,(name,receipt)
        print(name,'complete',flush=True)
    save()
    if not a.fast:
        run('build',['cargo','build','--release','--locked','--offline','--manifest-path',DOC/'observer/Cargo.toml','--target-dir',out/'target'])
        binary=out/'target/release/stericx-predictive-observer'
        for name,request,expected in [
            ('native_mapped_v1','mapped_original_v2/admitted_requests.json','native_mapped_v1/stdout.txt'),
            ('native_radius_retry_v1','radius_budget_retry_requests.json','native_radius_retry_v1/stdout.txt'),
            ('native_generated_v2','generated_new_v2/requests.json','native_generated_v2/stdout.txt'),
            ('native_quantum_v1','quantum_analysis_inputs_v1/requests.json','native_quantum_v1/stdout.txt'),
            ('native_high_accuracy_v1','structure_audit_v2/high_accuracy_requests.json','native_high_accuracy_v1/stdout.txt')]:
            run(name,[binary,BASE/request]);actual=out/name/'stdout.txt';expect=BASE/expected
            assert scientific(jsonl(actual))==scientific(jsonl(expect)),name
            checks.append(dict(name=name,exact_scientific_fields=True,rows=len(jsonl(actual)),request_sha256=sha(BASE/request),expected_sha256=sha(expect),actual_sha256=sha(actual)));save()
        import merge_radius_retry
        merge_radius_retry.BASE=out;merge_radius_retry.main()
        native=out/'native_complete_v2/stdout.txt'
    else:native=BASE/'native_complete_v2/stdout.txt'
    run('reduce_features',[sys.executable,DOC/'features.py','--input',native,'--out',out/'features'])
    actual=json.loads((out/'features/features.json').read_text());expected=json.loads((BASE/'features_complete_v2/features.json').read_text())
    assert scientific(actual)==scientific(expected),'features'
    checks.append(dict(name='all_feature_tables',exact_scientific_fields=True,ligands=len(actual)));save()
    run('fit_models',[sys.executable,DOC/'modeling.py','--features',out/'features/features.json','--out',out/'models'])
    for d in DATASETS:
        actual=json.loads((out/'models'/(d+'.json')).read_text());expected=json.loads((BASE/'models_v2'/(d+'.json')).read_text())
        assert scientific(actual)==scientific(expected),d
        checks.append(dict(name=d,all_models_folds_predictions_exact=True,n=actual['n']));save()
    for s,digest in source_hashes.items():assert sha(ROOT/s)==digest,s
    save(True);print('Every requested native result, final feature and model prediction reproduced.',flush=True)


if __name__=='__main__':main()
