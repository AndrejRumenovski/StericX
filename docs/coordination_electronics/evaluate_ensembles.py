"""Native same-species aggregation and matched exploratory ensemble prediction."""
import json,copy
from pathlib import Path
from collections import defaultdict
import numpy as np
import stericx
from common import BASE,ROOT,sha,write_json,utc
from extract_features import request
from ingest_lu import read_xyz
from modeling import prepare,evaluate,STERIC,ELECTRONIC

def rmsd(a,b):
    a=a-a.mean(0);b=b-b.mean(0);u,_,vt=np.linalg.svd(a.T@b);r=u@np.diag([1,1,np.linalg.det(u@vt)])@vt
    return float(np.sqrt(np.mean(np.sum((a@r-b)**2,axis=1))))

def main():
    source=BASE/'coordinated_ensembles_v1';out=BASE/'ensemble_models_v1';out.mkdir(exist_ok=False)
    records=json.loads((source/'results.json').read_text());lock=json.loads((source/'ensemble_prediction_lock.json').read_text());excluded=set(lock['exclusions'])
    groups=defaultdict(list);all_requests=[];dedup=[]
    for record in records:
        if record['job'] in excluded:continue
        r=copy.deepcopy(record['source']);job=ROOT/record['job'];path=job/'xtbopt.xyz';native=json.loads((job/'xtbout.json').read_text());es,coords=read_xyz(path);heavy=coords[[i for i,e in enumerate(es) if e!='H']]
        energy=native['total energy'];duplicate=None
        for other in groups[r['identity']]:
            difference=abs(energy-other['energy'])*627.5094740631
            if difference<.05 and rmsd(heavy,other['heavy'])<.1:duplicate=other['job'];break
        if duplicate:dedup.append(dict(job=record['job'],reused_state=duplicate));continue
        r['definition']['origin']='generated_model';r['definition']['provenance']='ETKDGv3 phosphine; explicit neutral singlet PdL model; GFN2-xTB tight gas-phase optimization; source donor mapping from Lu2022'
        r['method_as_printed']='new GFN2-xTB ETKDG-start PdL model; not established catalytic intermediate'
        provenance=dict(program='xTB',version=native['xtb version'],method='GFN2-xTB',basis='GFN2 element-specific minimal valence basis',ecp='GFN2 effective core/valence Hamiltonian',dispersion='self-consistent D4 in GFN2',solvent='gas',formal_charge=0,multiplicity=1,molecular_identity=r['definition']['identity'],geometry_sha256=sha(path),source=record['job'])
        electronic=dict(kind='xtb640',json=(job/'xtbout.json').read_text(),stdout=(job/'process/stdout.txt').read_text(),stderr=(job/'process/stderr.txt').read_text(),exit_code=record['receipt']['returncode'],wbo=(job/'wbo').read_text(),provenance=provenance,atomic_numbers=r['atomic_numbers'],atom_labels=r['atom_labels'])
        req=request(r,path,electronic,False);all_requests.append(req);groups[r['identity']].append(dict(request=req,energy=energy,heavy=heavy,job=record['job']))
    write_json(out/'deduplications.json',dedup);write_json(out/'requests.json',all_requests)
    features=stericx.molecular_features(all_requests,threads=2);write_json(out/'individual_features.json',features);assert all('Ok' in r for r in features)
    panels={'F_generated_first':{},'F_generated_minE':{},'G_mean':{},'G_electronic_weighted':{}};summaries={};cursor=0
    keys=STERIC+ELECTRONIC
    for name,states in groups.items():
        reqs=[s['request'] for s in states];rows=features[cursor:cursor+len(states)];cursor+=len(states)
        correspondence='same neutral singlet PdL formula and original atom mapping; ligand connectivity/stereo audited; short non-P heavy contacts excluded; duplicates removed by fixed geometric/energy rule; incomplete conformer search'
        mean=stericx.molecular_feature_ensemble(reqs,correspondence=correspondence)
        weighted=stericx.molecular_feature_ensemble(reqs,correspondence=correspondence,weighting=dict(kind='electronic_boltzmann',temperature_k=298.15,assumptions='incomplete gas-phase GFN2 minima candidates; one degeneracy per distinct sampled geometry; electronic energies approximate weighting only, not solution free energies or equilibrium populations'))
        panels['F_generated_first'][name]=[rows[0]['Ok']['features'][k]['value'] for k in keys]
        best=min(range(len(states)),key=lambda i:states[i]['energy']);panels['F_generated_minE'][name]=[rows[best]['Ok']['features'][k]['value'] for k in keys]
        panels['G_mean'][name]=[mean['statistics'][k]['mean'] for k in keys];panels['G_electronic_weighted'][name]=[weighted['statistics'][k]['weighted_mean'] for k in keys]
        summaries[name]=dict(states=[dict(job=s['job'],energy_hartree=s['energy']) for s in states],mean=mean,weighted=weighted)
    write_json(out/'ensemble_summaries.json',summaries)
    obs,controls,ligands=prepare();obs=[r for r in obs if r['ligand'] in groups];panels={**{k:{n:v for n,v in p.items() if n in groups} for k,p in controls.items()},**panels}
    write_json(out/'matched_dataset.json',obs);write_json(out/'panels.json',panels)
    write_json(out/'prefit_lock.json',dict(utc=utc(),controller_sha256=sha(Path(__file__)),source_lock_sha256=sha(source/'ensemble_prediction_lock.json'),dataset_sha256=sha(out/'matched_dataset.json'),panels_sha256=sha(out/'panels.json'),n_ligands=len(groups),n_observations=len(obs),n_unique_sampled_states=sum(len(s) for s in groups.values()),status='exploratory after primary single-state results; all controls now share this exact intersection'))
    summary=evaluate(obs,panels,ligands,'ridge','family','ensemble_matched',out);write_json(out/'summary.json',summary)
    print(json.dumps(dict(ligands=len(groups),observations=len(obs),states=sum(len(s) for s in groups.values()),deduplicated=len(dedup))))

if __name__=='__main__':main()
