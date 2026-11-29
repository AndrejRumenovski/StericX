"""Derive explicitly mapped ensembles without changing any original coordinates."""
import json
from rdkit import Chem
import numpy as np
from common import BASE,ROOT,write_json,sha
from prepare_structures import signature


def main():
    out=BASE/'mapped_original_v2';out.mkdir(exist_ok=False)
    requests=json.loads((BASE/'structure_audit_v2/requests.json').read_text());records=[];mapped=[]
    for q in requests:
        if q['ligand_id']==330:
            mapped.append({**q,'files':[],'mapping_errors':[{'error':'Source graph conflict; outside admitted model lane. Full-graph matching attempt exceeded practical cost in v1.'}]})
            continue
        d=out/str(q['ligand_id']);d.mkdir();template=None;files=[];errors=[]
        for f in q['files']:
            m=Chem.MolFromMolFile(str(ROOT/f['path']),removeHs=False)
            if template is None:template=Chem.Mol(m)
            if signature(m)==signature(template):
                match=tuple(range(m.GetNumAtoms()))
            elif Chem.MolToSmiles(Chem.RemoveHs(m),isomericSmiles=False)!=Chem.MolToSmiles(Chem.RemoveHs(template),isomericSmiles=False):
                match=()
            else:
                match=m.GetSubstructMatch(template,useChirality=False)
            if len(match)!=m.GetNumAtoms():
                errors.append(dict(identifier=f['identifier'],error='No full graph mapping to first exported conformer'))
                continue
            normalized=Chem.RenumberAtoms(m,list(match));assert signature(normalized)==signature(template)
            target=d/(f['identifier'].split(':')[-1]+'.sdf')
            target.write_text(Chem.MolToMolBlock(normalized)+'\n$$$$\n')
            reread=Chem.MolFromMolFile(str(target),removeHs=False)
            assert np.array_equal(reread.GetConformer().GetPositions(),m.GetConformer().GetPositions()[list(match)])
            records.append(dict(identifier=f['identifier'],original_path=f['path'],original_sha256=sha(ROOT/f['path']),
                mapped_path=str(target.relative_to(ROOT)),mapped_sha256=sha(target),new_index_to_original_index=list(match),
                coordinates_exactly_preserved=True,atom_order_changed=list(match)!=list(range(m.GetNumAtoms()))))
            files.append({**f,'path':str(target.relative_to(ROOT))})
        print(q['id'],len(files),len(errors),flush=True)
        mapped.append({**q,'lane':'published_explicit_atom_mapping','files':files,'mapping_errors':errors})
    write_json(out/'mapping.json',records,exclusive=True);write_json(out/'requests.json',mapped,exclusive=True)
    write_json(out/'summary.json',dict(conformers=len(records),permuted=sum(r['atom_order_changed'] for r in records),
        incomplete_ligands=[q['ligand_id'] for q in mapped if q['mapping_errors']]),exclusive=True)


if __name__=='__main__':main()
