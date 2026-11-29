"""Population sensitivity and matched small-subset modeling; retain negative results."""
import json,math
from pathlib import Path
from collections import Counter
import numpy as np
from scipy import stats
from common import BASE,ROOT,write_json,sha
from modeling import evaluate,paired

R=.0019872042586408316
HARTREE_TO_KCAL=627.5094740631


def weights(energies,T):
    e=np.asarray(energies);w=np.exp(-(e-e.min())/(R*T));return w/w.sum()


def main():
    out=BASE/'quantum_results_v1';out.mkdir(exist_ok=False);rng=np.random.default_rng(20261129)
    features=json.loads((BASE/'features_quantum_v1/features.json').read_text());data=[];cost=[]
    for d in ['quantum_historical_v2','quantum_new_v1','quantum_solvent_v1']:
        raw=json.loads((BASE/d/'results.json').read_text());assert raw['complete']
        for r in raw['records']:
            cost.append(dict(directory=d,identifier=r['identifier'],ligand_id=r['ligand_id'],converged=r['converged'],accepted=r['accepted'],
                wall_s=r['run']['wall_s'],cpu_s=r['run']['child_user_s']+r['run']['child_system_s'],
                cumulative_children_maxrss_kib=r['run']['cumulative_children_maxrss_kib'],rms_A=r.get('geometry_audit',{}).get('heavy_atom_rms_angstrom')))
    for f in features:
        e=np.array([r['energy']['value']*(HARTREE_TO_KCAL if r['energy']['unit']=='hartree' else 1) for r in f['conformers']]);x=np.array([r['conventional'] for r in f['conformers']]);temperatures=[]
        for T in [298.15,343.15,353.15,363.15,383.15,393.15,400.]:
            w=weights(e,T);mean=w@x
            if 'weighted_'+str(T) in f['features']:
                # Different last-decimal Hartree conversion constants are tolerated explicitly.
                np.testing.assert_allclose(mean,f['features']['weighted_'+str(T)],rtol=2e-8,atol=2e-8)
            sensitivity={}
            for width in [.5,1.]:
                perturbed=e+rng.uniform(-width,width,size=(2000,len(e)));shift=perturbed-perturbed.min(axis=1,keepdims=True)
                w2=np.exp(-shift/(R*T));w2/=w2.sum(axis=1,keepdims=True);means=w2@x
                sensitivity[str(width)]=dict(uniform_energy_half_width_kcal=width,draws=2000,descriptor_95_ranges=np.quantile(means,[.025,.975],axis=0).tolist(),descriptor_sd=means.std(axis=0).tolist())
            temperatures.append(dict(T_K=T,weights=w.tolist(),effective_states=float(1/(w*w).sum()),weighted_mean=mean.tolist(),energy_uncertainty=sensitivity))
        data.append(dict(id=f['id'],ligand_id=f['ligand_id'],lane=f['lane'],n_states=len(e),relative_energy_kcal=(e-e.min()).tolist(),
            descriptors_min=x.min(axis=0).tolist(),descriptors_max=x.max(axis=0).tolist(),descriptors_mean=x.mean(axis=0).tolist(),
            temperature_sensitivity=temperatures))
    dft=[]
    for job in json.loads((BASE/'dft_new_v1/selection.json').read_text()):
        d=BASE/'dft_new_v1'/job['identifier'].replace(':','_')
        result=json.loads((d/'result.json').read_text()) if (d/'result.json').exists() else dict(converged=False)
        result.update(identifier=job['identifier'],ligand_id=job['ligand_id']);dft.append(result)
    for mid in sorted({r['ligand_id'] for r in dft}):
        group=[r for r in dft if r['ligand_id']==mid and r['converged']]
        emin=min(r['energy_hartree'] for r in group)
        for r in group:r['relative_energy_kcal']=(r['energy_hartree']-emin)*HARTREE_TO_KCAL
    # Six structures are inadequate for confirmation; same-geometry energy comparison only.
    audit={r['ligand_id']:r for r in json.loads((BASE/'structure_audit_v2/audit.json').read_text())}
    obs={r['ligand_id']:r for r in json.loads((BASE/'ingestion_v2/observations.json').read_text()) if r['dataset']=='Niemeyer2016_Suzuki_author'}
    new=[r for r in features if r['lane'].startswith('quantum_new_v1:')]
    ids=sorted({r['ligand_id'] for r in new});models={};panels={}
    for kind in ['xtb','mmff_same_geometry']:
        source={r['ligand_id']:r for r in new if r['lane'].endswith(':'+kind)}
        panels[kind]=np.array([source[mid]['features']['weighted_298.15'] for mid in ids])
    y=np.array([obs[mid]['value'] for mid in ids]);groups=np.array([audit[mid]['family'] for mid in ids]);names=np.array([str(mid) for mid in ids])
    for label,x in panels.items():models[label]=evaluate(x,y,groups,names,'ridge')
    b=np.array([r['predicted'] for r in models['mmff_same_geometry']['predictions']]);c=np.array([r['predicted'] for r in models['xtb']['predictions']])
    comparison=paired(y,b,c,groups)
    write_json(out/'results.json',dict(populations=data,quantum_cost=cost,dft=dft,small_subset_models=models,paired= comparison,
        interpretation='Retrospective diagnostic on six source-selected structures with few broad families; incomplete conformer search; no solution free energies or mechanistic inference',
        constants=dict(R_kcal_mol_K=R,hartree_to_kcal_mol=HARTREE_TO_KCAL),seed=20261129),exclusive=True)
    print('jobs',dict(Counter(r['directory'] for r in cost)),'DFT',len(dft),'H2 diagnostic',comparison,flush=True)


if __name__=='__main__':main()
