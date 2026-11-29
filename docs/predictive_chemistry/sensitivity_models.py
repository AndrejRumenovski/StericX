"""Predeclared scaffold grouping and explicit source-conflict sensitivity lanes."""
import json
import numpy as np
from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold
from common import BASE,write_json
from modeling import evaluate,paired,DATASETS


def main():
    out=BASE/'model_sensitivity_v2';out.mkdir(exist_ok=False)
    audit={r['ligand_id']:r for r in json.loads((BASE/'structure_audit_v2/audit.json').read_text())}
    features={r['ligand_id']:r for r in json.loads((BASE/'features_complete_v2/features.json').read_text())}
    observations=json.loads((BASE/'ingestion_v2/observations.json').read_text())
    groups={mid:r['family']+'|'+(MurckoScaffold.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(r['source_smiles']),includeChirality=False) or 'acyclic') for mid,r in audit.items()}
    write_json(out/'group_assignment.json',groups,exclusive=True)
    results={}
    for dataset in DATASETS:
        for lane in ['scaffold','include_conflicting_401']:
            if lane=='include_conflicting_401' and not dataset.startswith('PHOSS'):continue
            rows=[r for r in observations if r['dataset']==dataset and r['value'] is not None and r['ligand_id'] in features and
                (audit[r['ligand_id']]['status']!='Conflicting' or lane=='include_conflicting_401' and r['ligand_id']==401)]
            rows.sort(key=lambda r:r['observation_id']);y=np.array([r['value'] for r in rows]);ids=np.array([r['observation_id'] for r in rows])
            g=np.array([groups[r['ligand_id']] if lane=='scaffold' else audit[r['ligand_id']]['family'] for r in rows])
            models={'A_train_mean':evaluate(np.zeros((len(rows),0)),y,g,ids,'mean')}
            for panel in ['B_single','C_mean','C_ensemble','D_single','E_single']:
                x=np.array([features[r['ligand_id']]['features'][panel] for r in rows]);models[panel]=evaluate(x,y,g,ids,'ridge')
            name=dataset+'_'+lane
            result=dict(n=len(rows),groups=len(set(g)),lane=lane,models=models,
                interpretation='Sensitivity only; source-conflict lane does not verify 401; scaffold lane refines broad primary groups without changing primary results')
            write_json(out/(name+'.json'),result,exclusive=True)
            results[name]=dict(n=len(rows),groups=len(set(g)),metrics={k:v['metrics'] for k,v in models.items()})
            print(name,len(rows),len(set(g)),flush=True)
    write_json(out/'summary.json',results,exclusive=True)


if __name__=='__main__':main()
