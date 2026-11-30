"""Matched representations, external references and legacy-convention control."""
import json,subprocess,copy
from pathlib import Path
import numpy as np
from common import ROOT,BASE,write_json,run,sha
from modeling import prepare,evaluate,STERIC

def main():
    out=BASE/'geometry_analysis_v2';out.mkdir(exist_ok=False)
    src=BASE/'features_v3';registry=json.loads((src/'registry.json').read_text());features=[json.loads(l)['Ok'] for l in (src/'results.jsonl').read_text().splitlines()]
    with (src/'requests.jsonl').open() as inp,(out/'represented.jsonl').open('x') as dest:
        subprocess.run([str(ROOT/'target/release/examples/coordination_reference')],stdin=inp,stdout=dest,check=True)
    exported=[json.loads(l) for l in (out/'represented.jsonl').read_text().splitlines()]
    receipt=run([str(ROOT/'.stericx/paton/reference/venv/bin/python'),str(ROOT/'docs/coordination_electronics/external_reference.py'),str(out/'represented.jsonl'),str(out/'external.json')],out/'external_process',timeout=600)
    assert receipt['returncode']==0
    external=json.loads((out/'external.json').read_text());comparisons=[]
    for r,f,e,x in zip(registry,features,exported,external):
        row=dict(**r,raw_sterimol=e['raw_sterimol'],continuous=e['continuous_sterimol'],morfeus=x['morfeus'],dbstep=x['dbstep'],native_vbur=f['features']['steric.grid_vbur']['value'],morfeus_vbur=x['morfeus_vbur'],legacy=e['legacy_three_plane_buried_volume'])
        comparisons.append(row)
    write_json(out/'references.json',comparisons)
    native={(r['lane'],r['identity'],r['representation'],r['selection']):f for r,f in zip(registry,features)}
    changes=[]
    def compare(name,a,b,label):
        common=sorted(a['features'].keys()&b['features'].keys())
        for key in common:
            av=a['features'][key]['value'];bv=b['features'][key]['value']
            if av is None or bv is None or not key.startswith(('steric.','coordination.')):continue
            changes.append(dict(ligand=name,comparison=label,feature=key,unit=a['features'][key]['unit'],reference=av,candidate=bv,delta=bv-av,absolute_delta=abs(bv-av),relative_delta=(bv-av)/abs(av) if abs(av)>1e-12 else None,
                reference_numerical_error=a['features'][key]['numerical_error_bound'],candidate_numerical_error=b['features'][key]['numerical_error_bound']))
    names=sorted({r['identity'] for r in registry if r['primary_eligible']})
    for n in names:
        for rep in ['PdL','PdL2']:compare(n,native['xtb_single_v2',n,'free','L1'],native['xtb_single_v2',n,rep,'L1'],'published_free_to_'+rep)
        for rep in ['free','PdL','PdL2']:
            if ('xtb_opt_v1',n,rep,'L1') in native:compare(n,native['xtb_single_v2',n,rep,'L1'],native['xtb_opt_v1',n,rep,'L1'],'GFN2_relaxation_'+rep)
    write_json(out/'matched_changes.json',changes)
    summary=[]
    for label in sorted({r['comparison'] for r in changes}):
        for k in STERIC:
            rr=[r for r in changes if r['comparison']==label and r['feature']==k]
            if rr:summary.append(dict(comparison=label,feature=k,n=len(rr),mean_delta=float(np.mean([r['delta'] for r in rr])),mean_absolute_delta=float(np.mean([r['absolute_delta'] for r in rr])),max_absolute_delta=max(r['absolute_delta'] for r in rr)))
    write_json(out/'change_summary.json',summary)
    obs,panels,ligands=prepare();legacy={}
    for r,e in zip(registry,exported):
        if r['lane']=='xtb_single_v2' and r['representation']=='free' and r['primary_eligible']:
            s=e['raw_sterimol'];legacy[r['identity']]=[e['conventional_coordination_L_plus_0p40'],s['b1'],s['b5'],e['legacy_three_plane_buried_volume']['percent_buried_volume']]
    # Explicitly secondary convention check, fixed already-selected protocol.
    evaluate(obs,{'B_legacy':legacy,'B_free':panels['B_free']},ligands,'ridge','family','legacy_convention',out)
    write_json(out/'receipt.json',dict(controller_sha256=sha(Path(__file__)),matched_structures=len(features),external_process=receipt,legacy_control='secondary; fixed nested protocol; historical +0.40 L and three-plane volume'))
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
