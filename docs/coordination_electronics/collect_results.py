"""Portable compact scientific evidence; no fitting or response-driven selection."""
import json,csv,shutil
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.stats import spearmanr
from common import ROOT,BASE,DOC,write_json,sha
from modeling import metrics,STERIC

def load(path):return json.loads((BASE/path).read_text())
def jl(path):return [json.loads(x) for x in (BASE/path).read_text().splitlines()]
def main():
    out=DOC/'results';out.mkdir(exist_ok=False)
    datasets={name:load(path) for name,path in {
        'models':'models_v1/summary.json','paired':'models_v1/paired_comparisons.json','domains':'models_v1/domain_policies.json',
        'ensemble':'ensemble_models_v1/summary.json','source_sensitivity':'source_sensitivity_v1/summary.json','axis_controls':'axis_controls_v1/summary.json',
        'historical':'historical_reliability_v1/summary.json','fractional':'historical_reliability_v1/fractional_summary.json','geometry_changes':'geometry_analysis_v2/change_summary.json',
        'original_rate_audit':'evidence_audit_v2/original_rates.json','evidence_audit':'evidence_audit_v2/summary.json'}.items()}
    for name,data in datasets.items():write_json(out/(name+'.json'),data)
    # Flatten all scored model variants, including negative results, to a compact CSV.
    with (out/'model_metrics.csv').open('x') as f:
        keys=['analysis','lane','split','estimator','panel','n','mae','rmse','r2','bias','coverage','accepted_mae','known_family_coverage'];w=csv.DictWriter(f,keys);w.writeheader()
        for analysis in ['models','ensemble','source_sensitivity','axis_controls']:
            for r in datasets[analysis]:w.writerow({**{k:r.get(k) for k in keys if k not in ['analysis','n','mae','rmse','r2','bias','accepted_mae']},'analysis':analysis,**r['metrics'],'accepted_mae':r['accepted_metrics']['mae']})
    ref=load('geometry_analysis_v2/references.json');reference={}
    for selection in ['all','L1']:
        rows=ref if selection=='all' else [r for r in ref if r['selection']=='L1']
        for tool in ['morfeus','dbstep']:
            for key in ['l','b1','b5']:
                d=np.array([r[tool][key]-r['raw_sterimol'][key] for r in rows]);reference[f'{selection}/{tool}/{key}']=dict(n=len(d),mae=float(abs(d).mean()),max_abs=float(abs(d).max()))
        d=np.array([r['morfeus_vbur']-r['native_vbur'] for r in rows]);reference[f'{selection}/morfeus/vbur']=dict(n=len(d),mae=float(abs(d).mean()),max_abs=float(abs(d).max()))
    native=[x['Ok'] for x in jl('features_v3/results.jsonl')];certs=[x['certified'] for x in native if x['certified']]
    profile=[entry['result'] for x in native if x['radius_profile'] for entry in x['radius_profile']['entries'] if entry['result']]
    reference['certificates']=dict(total_requests=len(certs),all_regions_target_met=sum(c['target_met'] for c in certs),total_target_met=sum(c['total']['target_met'] for c in certs),
        max_total_error_pp=max(c['total']['percent_buried_volume']['absolute_error_bound'] for c in certs),profile_integrations=len(profile),profile_all_regions_target_met=sum(c['target_met'] for c in profile))
    # DBSTEP uses max(abs(z)+r), whereas this directional L uses max(z+r).
    represented=jl('geometry_analysis_v2/represented.jsonl');proof=[]
    for r,x in zip(ref,represented):
        center=np.array(x['center']);coords=np.array([a['position'] for a in x['atoms']])-center;radii=np.array([a['radius'] for a in x['atoms']]);u=coords[x['donor_local']];u=u/np.linalg.norm(u);z=coords@u
        forward=float((z+radii).max());symmetric=float((abs(z)+radii).max());proof.append(dict(identity=r['identity'],selection=r['selection'],forward_L=forward,absolute_axis_L=symmetric,native_error=r['raw_sterimol']['l']-forward,dbstep_error=r['dbstep']['l']-symmetric))
    reference['independent_L_equations']=dict(max_native_error=max(abs(r['native_error']) for r in proof),max_dbstep_error=max(abs(r['dbstep_error']) for r in proof),different_definitions=True)
    write_json(out/'geometry_reference.json',reference);write_json(out/'L_definition_witnesses.json',proof)
    # Exact atom mappings and source hashes remain in full registries, with source
    # coordinates copied byte-for-byte so small structure evidence travels with git.
    structures=out/'structures';structures.mkdir();registry=[]
    for r in load('lu_ingestion_v2/structures.json'):
        source=ROOT/r['path'];name=source.name;shutil.copyfile(source,structures/name);copy=dict(r);copy['portable_xyz']='results/structures/'+name;registry.append(copy)
    for r in load('crystals_v3/registry.json'):
        source=ROOT/r['path'];name=source.name;shutil.copyfile(source,structures/name);copy=dict(r);copy['portable_xyz']='results/structures/'+name;registry.append(copy)
    write_json(out/'structure_registry.json',registry)
    write_json(out/'experimental_observations.json',load('lu_ingestion_v2/observations.json'))
    write_json(out/'ligand_identities.json',load('lu_ingestion_v2/ligands.json'))
    # Ni occupancy and directional geometry remain separate policies.
    ni=[]
    for r,f in zip(load('nickel_comparison_v1/registry.json'),load('nickel_comparison_v1/results.json')):
        if 'Ok' not in f:continue
        row=f['Ok'];ni.append({**r,'features':{k:v for k,v in row['features'].items() if k.startswith(('coordination.','steric.'))}})
    write_json(out/'nickel_features.json',ni)
    # A paired ensemble comparison on the exact 370-observation intersection.
    rows=load('ensemble_models_v1/ensemble_matched_family_ridge_predictions.json');panels=defaultdict(dict)
    for r in rows:panels[r['panel']][r['observation_id']]=r
    paired=[];rng=np.random.default_rng(20261130)
    for a,b in [('F_generated_first','G_mean'),('F_generated_first','G_electronic_weighted'),('F_generated_minE','G_electronic_weighted')]:
        keys=sorted(panels[a]);assert keys==sorted(panels[b]);groups=sorted({r['family'] for r in panels[a].values()});n=[];ea=[];eb=[]
        for g in groups:
            ia=[i for i in keys if panels[a][i]['family']==g];n.append(len(ia));ea.append(sum(panels[a][i]['residual']**2 for i in ia));eb.append(sum(panels[b][i]['residual']**2 for i in ia))
        c=rng.multinomial(len(groups),np.ones(len(groups))/len(groups),size=10000);delta=np.sqrt((c@eb)/(c@n))-np.sqrt((c@ea)/(c@n))
        paired.append(dict(baseline=a,candidate=b,n_observations=len(keys),n_families=len(groups),delta_rmse=float(np.sqrt(sum(eb)/sum(n))-np.sqrt(sum(ea)/sum(n))),bootstrap95=np.quantile(delta,[.025,.975]).tolist(),interpretation='fixed predictions, three families, exploratory; no calibration'))
    write_json(out/'ensemble_paired.json',paired)
    # Disagreement is a descriptive OOF diagnostic, not an error-tuned threshold.
    disagreement=[]
    for panel in ['B_free','D_free','F_PdL2']:
        byid=defaultdict(list);observed={};ridge={}
        for kind in ['ridge','ols','elastic_net','pls','huber','gpr']:
            for r in load(f'models_v1/primary_family_{kind}_predictions.json'):
                if r['panel']==panel:
                    byid[r['observation_id']].append(r['prediction']);observed[r['observation_id']]=r['observed']
                    if kind=='ridge':ridge[r['observation_id']]=abs(r['residual'])
        sd=[np.std(byid[i]) for i in sorted(byid)];errors=[ridge[i] for i in sorted(byid)];rho,p=spearmanr(sd,errors)
        disagreement.append(dict(panel=panel,n=len(sd),spearman_disagreement_absolute_error=float(rho),p_value_not_used_for_claims=float(p),note='repeated ligands violate IID p-value interpretation; descriptive only; no threshold fitted to outer errors'))
    write_json(out/'model_disagreement.json',disagreement)
    legacy=load('geometry_analysis_v2/legacy_convention_family_ridge_predictions.json');legacy_metrics={}
    for p in sorted({r['panel'] for r in legacy}):
        rr=[r for r in legacy if r['panel']==p];legacy_metrics[p]=metrics([r['observed'] for r in rr],[r['prediction'] for r in rr])
    write_json(out/'legacy_convention.json',legacy_metrics)
    write_json(out/'collection_receipt.json',dict(controller_sha256=sha(Path(__file__)),source_paths='All full raw files under .stericx/coordination_electronics; exact inputs and failed runs preserved',source_registry_entries=len(registry)))
    print(json.dumps(dict(external=reference,legacy=legacy_metrics,ensemble_paired=paired),indent=2))

if __name__=='__main__':main()
