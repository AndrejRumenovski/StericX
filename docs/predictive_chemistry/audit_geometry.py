"""Check covalent geometry independently of encoded SDF bonds, without outcomes."""
import json
from collections import Counter
import numpy as np
from rdkit import Chem
from rdkit.Chem import rdDetermineBonds
from common import BASE,write_json
from quantum import graph_edges


def main():
    rows=json.loads((BASE/'structure_audit_v2/audit.json').read_text());records=[]
    for row in rows:
        if row['ligand_id']==330:continue
        for r in row['records']:
            m=Chem.MolFromMolFile(r['path'],removeHs=False)
            inferred=Chem.MolFromXYZBlock(Chem.MolToXYZBlock(m))
            rdDetermineBonds.DetermineConnectivity(inferred,useVdw=True,covFactor=1.3)
            missing=sorted(graph_edges(m)-graph_edges(inferred));extra=sorted(graph_edges(inferred)-graph_edges(m))
            xyz=m.GetConformer().GetPositions();lengths=[float(np.linalg.norm(xyz[a]-xyz[b])) for a,b in graph_edges(m)]
            records.append(dict(ligand_id=row['ligand_id'],identifier=r['identifier'],missing_bonds=missing,extra_contacts=extra,
                shortest_bond_A=min(lengths),longest_bond_A=max(lengths),consistent=not(missing or extra)))
    write_json(BASE/'geometry_audit_v1.json',dict(records=records,n=len(records),consistent=sum(r['consistent'] for r in records),
        issues_by_ligand=dict(Counter(r['ligand_id'] for r in records if not r['consistent'])),
        method='RDKit covalent-connectivity inference, 1.3 covalent-radius factor; diagnostic cutoffs are not a quantum bond order'),exclusive=True)
    print('n',len(records),'issues',sum(not r['consistent'] for r in records),flush=True)


if __name__=='__main__':main()
