"""Compare numerical integration error to conformer and fixed-fit uncertainty."""
import json,math
import numpy as np
from common import BASE,write_json
from modeling import evaluate,paired


def stats(values):
    a=np.asarray(values,dtype=float)
    return dict(n=len(a),minimum=float(a.min()),median=float(np.median(a)),maximum=float(a.max()),mean=float(a.mean()))


def main():
    out=BASE/'precision_results_v1';out.mkdir(exist_ok=False)
    features=json.loads((BASE/'features_complete_v2/features.json').read_text());byid={r['ligand_id']:r for r in features}
    numerical=[r for f in features for r in f['numerical']]
    high=json.loads((BASE/'features_high_accuracy_v1/features.json').read_text());comparisons=[]
    for f in high:
        normal=byid[f['ligand_id']]
        comparisons.append(dict(ligand_id=f['ligand_id'],certified_total_difference_pp=f['features']['B_certified'][3]-normal['features']['B_certified'][3],
            regional_difference=(np.array(f['features']['D_single'][5:])-normal['features']['D_single'][5:]).tolist(),
            profile_difference=(np.array(f['profiles_first'])-normal['profiles_first']).tolist(),
            normal_total_bound_pp=normal['numerical'][0]['certified_total_bound_pp'],tight_total_bound_pp=f['numerical'][0]['certified_total_bound_pp']))
    bounds=[];den=4*np.pi*3.5**3/3/8
    for dataset in ['Niemeyer2016_Suzuki_author','Niemeyer2016_Heck','PHOSS_C','PHOSS_D']:
        models=json.loads((BASE/'models_v2'/(dataset+'.json')).read_text());obs={r['observation_id']:r for r in models['rows']}
        for panel in ['B_certified','D_single','D_mean']:
            model=models['models'][panel]
            for fold in model['folds']:
                coeff=np.abs(fold['standardized_coefficients'])/np.array(fold['training_scaler_scale'])
                for oid in fold['test_ids']:
                    f=byid[obs[oid]['ligand_id']];n=f['numerical'][0]
                    error=np.zeros(len(coeff))
                    if panel=='B_certified':error[3]=n['certified_total_bound_pp']
                    else:
                        b=n['max_region_bound_A3'] if panel=='D_single' else max(x['max_region_bound_A3'] for x in f['numerical'])
                        error[5:]=[b,b,2*b,b,b,b/den*100]
                    bounds.append(dict(dataset=dataset,panel=panel,observation_id=oid,conditional_prediction_bound=float(coeff@error)))
    generated={r['ligand_id']:r for r in json.loads((BASE/'features_generated_v2/features.json').read_text())}
    quantum={r['ligand_id']:r for r in json.loads((BASE/'features_quantum_v1/features.json').read_text()) if r['lane'].startswith('quantum_new_v1:') and r['lane'].endswith(':xtb')}
    preparation=[]
    for mid in sorted(generated):
        a,b,c=byid[mid],generated[mid],quantum[mid]
        preparation.append(dict(ligand_id=mid,n_original=a['n_conformers'],n_mmff=b['n_conformers'],n_xtb=c['n_conformers'],
            original=a['features'],mmff=b['features'],xtb=c['features'],
            mmff_mean_minus_original_mean=(np.array(b['features']['C_mean'])-a['features']['C_mean']).tolist(),
            xtb_mean_minus_mmff_mean=(np.array(c['features']['C_mean'])-b['features']['C_mean']).tolist(),
            interpretation='Coverage differs between original/full MMFF/xTB subset; these geometry-plus-membership differences are not an isolated energy effect'))
    ids=sorted(generated);names=np.array([str(mid) for mid in ids])
    audit={r['ligand_id']:r for r in json.loads((BASE/'structure_audit_v2/audit.json').read_text())}
    observations={r['ligand_id']:r for r in json.loads((BASE/'ingestion_v2/observations.json').read_text()) if r['dataset']=='Niemeyer2016_Suzuki_author'}
    y=np.array([observations[mid]['value'] for mid in ids]);groups=np.array([audit[mid]['family'] for mid in ids])
    subset_models={'training_mean':evaluate(np.zeros((len(ids),0)),y,groups,names,'mean')}
    for label,table,key in [('original_first',byid,'B_single'),('original_mean',byid,'C_mean'),
        ('MMFF_first_retained_embedding',generated,'B_single'),('MMFF_mean',generated,'C_mean'),
        ('MMFF_weighted',generated,'weighted_298.15'),('xTB_mean',quantum,'C_mean'),('xTB_weighted',quantum,'weighted_298.15')]:
        x=np.array([table[mid]['features'][key] for mid in ids]);subset_models[label]=evaluate(x,y,groups,names,'ridge')
    write_json(out/'matched_preparation_models.json',dict(models=subset_models,n=len(ids),families=len(set(groups)),
        scope='Retrospective six-ligand preparation diagnostic, identical observations and tuning. Geometry and state membership differ between methods; no independent validation claim.'),exclusive=True)
    write_json(out/'results.json',dict(grid_certified_total_abs_difference_pp=stats([abs(r['grid_minus_certified_total_pp']) for r in numerical]),
        certified_total_bound_pp=stats([r['certified_total_bound_pp'] for r in numerical]),
        conformer_total_sd_pp=stats([r['conformer_sd'][3] for r in features]),
        conformer_L_sd_A=stats([r['conformer_sd'][0] for r in features]),
        grid_certified_regional_abs_difference_by_feature=[stats([abs(r['grid_minus_certified_region'][j]) for r in numerical]) for j in range(6)],
        higher_accuracy=comparisons,conditional_prediction_bounds=bounds,preparation_comparisons=preparation,
        bound_scope='For frozen fitted linear coefficients only. Does not bound training perturbations, model retuning, molecular geometry, experimental uncertainty or external extrapolation.'),exclusive=True)


if __name__=='__main__':main()
