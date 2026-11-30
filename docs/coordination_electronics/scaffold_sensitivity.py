"""Explicit Murcko-scaffold holdout, secondary and matched to the primary panel."""
import copy,json
from pathlib import Path
import numpy as np
from rdkit.Chem.Scaffolds import MurckoScaffold
import modeling as model
from common import BASE,write_json,sha,utc

def main():
    out=BASE/'scaffold_sensitivity_v1';out.mkdir(exist_ok=False)
    obs,panels,ligands=model.prepare();obs=copy.deepcopy(obs)
    scaffolds={n:MurckoScaffold.MurckoScaffoldSmiles(smiles=r['smiles']) for n,r in ligands.items()}
    for r in obs:r['scaffold']=scaffolds[r['ligand']]
    groups=np.array([r['scaffold'] for r in obs]);splits=[(g,groups!=g,groups==g) for g in sorted(set(groups))]
    audits=[]
    for g,train,test in splits:
        tr={r['ligand'] for r,t in zip(obs,train) if t};te={r['ligand'] for r,t in zip(obs,test) if t};assert not tr&te
        audits.append(dict(scaffold=g,training_ligands=sorted(tr),test_ligands=sorted(te),training_n=int(train.sum()),test_n=int(test.sum())))
    write_json(out/'dataset.json',obs);write_json(out/'panels.json',panels)
    write_json(out/'prefit_lock.json',dict(utc=utc(),controller_sha256=sha(Path(__file__)),data_sha256=sha(out/'dataset.json'),panels_sha256=sha(out/'panels.json'),scaffolds=scaffolds,folds=audits,
        status='secondary added after primary analysis; no primary protocol or hyperparameters changed',warning='Empty Murcko scaffolds combine distinct acyclic phosphines; tiny singleton scaffolds and reused substrates limit generalization claims',inner='unchanged leave-structural-family-out tuning; training-only scaling and domains'))
    original=model.split_masks
    model.split_masks=lambda observations,mode:splits if mode=='scaffold' else original(observations,mode)
    summary=model.evaluate(obs,panels,ligands,'ridge','scaffold','secondary_scaffold',out)
    write_json(out/'summary.json',summary);print(json.dumps(dict(folds=len(splits),observations=len(obs),panels=len(summary))))

if __name__=='__main__':main()
