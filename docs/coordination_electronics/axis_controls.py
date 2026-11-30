"""Separate geometry changes from actual-metal versus virtual-center conventions."""
import json,copy
from pathlib import Path
import numpy as np
import stericx
from common import ROOT,BASE,write_json,sha,utc
from modeling import prepare,evaluate,STERIC
from ingest_lu import read_xyz

def main():
    out=BASE/'axis_controls_v1';out.mkdir(exist_ok=False)
    original=json.loads((BASE/'lu_ingestion_v2/structures.json').read_text());requests=[];registry=[]
    for r in original:
        if r['representation']=='free' or r['identity']=='P(sBu)3':continue
        es,c=read_xyz(ROOT/r['path']);lig=r['definition']['ligands'][0];indices=lig['atom_indices'];mapping=r['mappings'][0];donor=mapping['donor_indices'][0];neighbors=mapping['donor_neighbors']
        local={old:new for new,old in enumerate(indices)}
        xyz=str(len(indices))+'\nExtracted published coordinated ligand; virtual-axis control, not isolated optimized structure\n'+''.join(f'{es[i]} '+' '.join(f'{v:.12f}' for v in c[i])+'\n' for i in indices)
        virtual=-np.sum([(c[i]-c[donor])/np.linalg.norm(c[i]-c[donor]) for i in neighbors],axis=0);virtual/=np.linalg.norm(virtual)
        actual=c[r['definition']['metal_index']]-c[donor];distance=np.linalg.norm(actual);angle=float(np.degrees(np.arccos(np.clip(virtual@(actual/distance),-1,1))))
        requests.append(dict(identity=r['identity']+':'+r['representation']+':virtual_control',xyz=xyz,geometry_provenance='published coordinated ligand extracted without relaxation; '+r['path'],
            definition=dict(kind='free_ligand',donor_index=local[donor],neighbors=[local[i] for i in neighbors],plane_index=local[neighbors[0]]),
            config=dict(sphere_radius=3.5,density=.001,center_distance=2.28,radii_scale=1.17,include_hydrogens=False),certified=None,profile_radii=[],electronic=None))
        registry.append(dict(identity=r['identity'],representation=r['representation'],metal_donor_angstrom=float(distance),axis_misalignment_degrees=angle,original_atom_indices=indices))
    write_json(out/'prefit_lock.json',dict(utc=utc(),secondary='post-primary definition sensitivity; same fixed features and nested estimator; no new hyperparameter search',n_structures=len(requests),controller_sha256=sha(Path(__file__))))
    write_json(out/'requests.json',requests);write_json(out/'registry.json',registry)
    results=stericx.molecular_features(requests,threads=2);write_json(out/'results.json',results);assert all('Ok' in r for r in results)
    obs,controls,ligands=prepare();panels={'B_free':controls['B_free'],'C_PdL':controls['C_PdL'],'C_PdL2':controls['C_PdL2'],'C_virtual_PdL':{},'C_virtual_PdL2':{}}
    for r,f in zip(registry,results):panels['C_virtual_'+r['representation']][r['identity']]=[f['Ok']['features'][k]['value'] for k in STERIC]
    write_json(out/'panels.json',panels);summary=evaluate(obs,panels,ligands,'ridge','family','axis_control',out);write_json(out/'summary.json',summary)
    print(json.dumps([(r['panel'],r['metrics']['rmse']) for r in summary]))

if __name__=='__main__':main()
