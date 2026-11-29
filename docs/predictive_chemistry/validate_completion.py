"""Check immutable baseline, protocol, results and actual completion receipts."""
import argparse,json,subprocess
from pathlib import Path
from common import BASE,DOC,ROOT,sha,write_json


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    baseline=json.loads((DOC/'baseline_manifest.json').read_text())
    for name,r in {**baseline['files'],**baseline['historical']}.items():assert sha(ROOT/name)==r['sha256'],name
    lock=json.loads((DOC/'protocol_lock.json').read_text())
    assert sha(DOC/'RESEARCH_PROTOCOL.md') in lock.values(),'protocol'
    results=json.loads((DOC/'results/manifest.json').read_text())
    for name,digest in results['files'].items():assert sha(DOC/name)==digest,name
    replay=json.loads((BASE/'reproduction_v1/summary.json').read_text());assert replay['complete'] and not replay['fast']
    for name,digest in replay['source_hashes'].items():assert sha(ROOT/name)==digest,name
    historical=json.loads((BASE/'regression/exact_comparison_v1/summary.json').read_text());assert historical['exact'] and historical['total_rows']==128021
    chemistry=json.loads((ROOT/'.stericx/experimental_validation/predictive_campaign_replay_v1/summary.json').read_text());assert chemistry['all_checks_passed']
    engineering=json.loads((BASE/'engineering_v1/summary.json').read_text())
    for r in engineering['runs']:
        if r['name'] in ['rust_tests','msrv']:continue
        assert r['returncode']==0,r['name']
    corrected={}
    for name in ['engineering_corrected_rust','engineering_corrected_msrv']:
        r=json.loads((BASE/name/'receipt.json').read_text());assert r['returncode']==0;corrected[name]=r
    references={}
    for lane in ['references_inferred_v1','references_topology_v1']:
        r=json.loads((BASE/'regression'/lane/'result.json').read_text());assert r['commands_completed']
        assert all(v['returncode']==0 for v in r['runs']);references[lane]=dict(commands=len(r['runs']),scientific_pass=r['scientific_pass'],
            interpretation='Controller deliberately leaves scientific_pass false pending residual/convention interpretation; command success is not all-reference numerical equivalence.')
    assert 'Ran 5 tests' in (BASE/'pipeline_tests_final.log').read_text() and '\nOK\n' in (BASE/'pipeline_tests_final.log').read_text()
    prep=json.loads((BASE/'preparation_profile_v1/summary.json').read_text());assert prep['complete']
    for name in ['BASELINE','STEREOCHEMISTRY_AUDIT','DATASET_REGISTRY','QUANTUM_CONFORMER_STUDY','RESEARCH_PROTOCOL','DESCRIPTOR_RELEVANCE','STATISTICAL_RESULTS','PERFORMANCE','REPRODUCIBILITY','FINAL_REPORT']:
        assert (DOC/(name+'.md')).exists(),name
    status=dict(baseline_files_unchanged=len(baseline['files']),historical_lanes_unchanged=len(baseline['historical']),
        historical_rows_exact=128021,protocol_unchanged=True,result_artifacts_exact=len(results['files']),
        fresh_native_feature_model_reproduction=replay,preparation_reproduction=prep,
        historical_chemistry_reproduction=chemistry,corrected_rust_receipts=corrected,independent_references=references,
        engineering_runs=engineering['runs'],new_pipeline_tests=5,
        production_diff=subprocess.check_output(['git','diff',baseline['commit'],'--','src','tests','python','Cargo.toml','Cargo.lock','examples'],cwd=ROOT).decode(),
        limits=['external primary not evaluated','source conflicts retained','reference convention residuals retained','four historical stringent numerical-budget failures retained'])
    assert not status['production_diff'],'production changed'
    write_json(a.output,status,exclusive=True);print('Baseline, protocol, fresh reproduction and regression receipts verified.',flush=True)


if __name__=='__main__':main()
