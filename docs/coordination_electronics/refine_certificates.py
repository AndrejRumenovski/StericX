"""Explicit larger-budget validation; preserve budget-limited original intervals."""
import json,copy
from pathlib import Path
import stericx
from common import BASE,write_json,sha,utc

def main():
    out=BASE/'certificate_refinement_v1';out.mkdir(exist_ok=False)
    lu=[json.loads(l) for l in (BASE/'features_v3/requests.jsonl').read_text().splitlines()];lr=[json.loads(l) for l in (BASE/'features_v3/results.jsonl').read_text().splitlines()]
    ni=json.loads((BASE/'nickel_comparison_v1/requests.json').read_text());nr=json.loads((BASE/'nickel_comparison_v1/results.json').read_text())
    pairs=[(q,r['Ok']) for q,r in zip(lu+ni,lr+nr) if q['certified'] and 'Ok' in r]
    reqs=[]
    for q,_ in pairs:
        q=copy.deepcopy(q);q['certified']['max_cells']=200000;reqs.append(q)
    write_json(out/'lock.json',dict(utc=utc(),requests=len(reqs),old_budget=12000,new_budget=200000,absolute_tolerance_angstrom3=.5,reason='validate interval containment and distinguish target achievement from budget exhaustion; no model features or tuning changed',controller_sha256=sha(Path(__file__))))
    results=stericx.molecular_features(reqs,threads=2);write_json(out/'results.json',results);audit=[]
    for (q,old),new in zip(pairs,results):
        assert 'Ok' in new;new=new['Ok'];a=old['certified']['total'];b=new['certified']['total']
        assert b['lower_bound_angstrom3']>=a['lower_bound_angstrom3']-1e-10 and b['upper_bound_angstrom3']<=a['upper_bound_angstrom3']+1e-10
        for k in ['steric.L','steric.B1','steric.B5','steric.grid_vbur']:assert old['features'][k]==new['features'][k]
        profile=new['radius_profile'];audit.append(dict(identity=q['identity'],selection=q['definition'].get('selection'),old_total=a,new_total=b,
            all_regions_target_met=new['certified']['target_met'],cells=new['certified']['cells_evaluated'],profile_all_targets_met=profile['all_targets_met'],
            profile_results=[dict(radius_angstrom=x['radius_angstrom'],result=x['result']['total'],all_regions_target_met=x['result']['target_met']) for x in profile['entries']]))
    write_json(out/'audit.json',audit);write_json(out/'summary.json',dict(requests=len(audit),total_target_met=sum(r['new_total']['target_met'] for r in audit),all_regions_target_met=sum(r['all_regions_target_met'] for r in audit),profiles_all_targets_met=sum(r['profile_all_targets_met'] for r in audit),max_total_error_pp=max(r['new_total']['percent_buried_volume']['absolute_error_bound'] for r in audit),all_intervals_nested=True,steric_model_features_exact=True))
    print((out/'summary.json').read_text())

if __name__=='__main__':main()
