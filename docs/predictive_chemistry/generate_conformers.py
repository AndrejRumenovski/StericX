"""Prospectively selected ETKDG/MMFF lane; retain duplicates and failed inputs."""
import json,time
import numpy as np
from rdkit import Chem, rdBase
from rdkit.Chem import AllChem, rdMolAlign
from common import BASE,ROOT,sha,write_json
from quantum import geometry_audit


def main():
    out=BASE/'generated_new_v2';out.mkdir(exist_ok=False)
    selection=json.loads((BASE/'structure_audit_v2/quantum_selection_v2.json').read_text())
    write_json(out/'selection.json',selection,exclusive=True)
    requests=[];records=[];start=time.monotonic()
    for row in selection['subset']:
        mid=row['ligand_id'];d=out/str(mid);d.mkdir()
        source=json.loads((BASE/f'sources/structures/{mid}/molecule.json').read_text())
        mol=Chem.AddHs(Chem.MolFromSmiles(source['smiles']))
        opts=AllChem.ETKDGv3();opts.randomSeed=20261129;opts.numThreads=1
        opts.enforceChirality=True;opts.pruneRmsThresh=.25;opts.onlyHeavyAtomsForRMS=True
        ids=list(AllChem.EmbedMultipleConfs(mol,20,opts));candidates=[];ligand_start=time.monotonic()
        for cid in ids:
            original=Chem.Mol(mol);original.RemoveAllConformers();original.AddConformer(mol.GetConformer(cid),assignId=True)
            raw=d/f'{cid}_embedded.sdf';raw.write_text(Chem.MolToMolBlock(original)+'\n$$$$\n')
            opt=Chem.Mol(original);props=AllChem.MMFFGetMoleculeProperties(opt,mmffVariant='MMFF94')
            record=dict(ligand_id=mid,conformer_id=cid,embedded_sha256=sha(raw),rdkit_version=rdBase.rdkitVersion,seed=20261129)
            if props is None:
                record.update(accepted=False,error='MMFF parameters unavailable');records.append(record);continue
            ff=AllChem.MMFFGetMoleculeForceField(opt,props);status=ff.Minimize(maxIts=2000)
            target=d/f'{cid}_optimized.sdf';target.write_text(Chem.MolToMolBlock(opt)+'\n$$$$\n')
            saved=Chem.MolFromMolFile(str(target),removeHs=False)
            energy=AllChem.MMFFGetMoleculeForceField(saved,AllChem.MMFFGetMoleculeProperties(saved,mmffVariant='MMFF94')).CalcEnergy()
            check=geometry_audit(original,saved)
            record.update(convergence_code=status,energy_kcal_mol=energy,optimized_path=str(target.relative_to(ROOT)),
                optimized_sha256=sha(target),geometry_audit=check,accepted=status==0 and check['accepted'])
            records.append(record)
            if record['accepted']:candidates.append((energy,cid,saved,record))
        retained=[]
        for energy,cid,mol,record in sorted(candidates,key=lambda t:(t[0],t[1])):
            distances=[float(rdMolAlign.GetBestRMS(Chem.RemoveHs(Chem.Mol(mol)),Chem.RemoveHs(Chem.Mol(m)))) for _,_,m,_ in retained]
            record['minimum_rms_to_previously_retained_A']=min(distances) if distances else None
            record['duplicate_of']=retained[int(np.argmin(distances))][1] if distances and min(distances)<.25 else None
            if record['duplicate_of'] is None:retained.append((energy,cid,mol,record))
        files=[dict(path=r['optimized_path'],identifier=f'ETKDG:{mid}:20261129:{cid}',energy=dict(value=e,unit='kcal_mol',kind='force_field',
            model=f'RDKit {rdBase.rdkitVersion} MMFF94; single point on serialized optimized SDF; gas; no entropy',provenance=r['optimized_path'],temperature_k=None,degeneracy=1)) for e,cid,m,r in retained]
        files.sort(key=lambda f:int(f['identifier'].split(':')[-1]))
        requests.append(dict(id=f'generated_new_{mid}',ligand_id=mid,lane='ETKDG_MMFF_new',certified=True,files=files))
        print(mid,'embedded',len(ids),'retained',len(files),'seconds',time.monotonic()-ligand_start,flush=True)
    write_json(out/'requests.json',requests,exclusive=True)
    write_json(out/'xtb_requests.json',[{**r,'files':sorted(r['files'],key=lambda f:(f['energy']['value'],f['identifier']))[:5]} for r in requests],exclusive=True)
    write_json(out/'records.json',dict(records=records,wall_s=time.monotonic()-start),exclusive=True)


if __name__=='__main__':main()
