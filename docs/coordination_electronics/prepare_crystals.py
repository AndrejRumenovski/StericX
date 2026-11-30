"""Expand deposited symmetry, extract one complete Ni(dppe)Cl2 molecule, audit bonds."""
import itertools
import argparse
import json
from pathlib import Path
from collections import Counter
import gemmi
import numpy as np
from rdkit import Chem
from common import BASE,ROOT,sha,write_json
from ingest_lu import graph,match_fragment

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    out=parser.parse_args().output.resolve();out.mkdir(exist_ok=False);records=[]
    for code in ['2012029','2012030','2012031']:
        path=BASE/f'sources/cod_{code}.cif';b=gemmi.cif.read_file(str(path)).sole_block()
        s=gemmi.make_small_structure_from_block(b)
        nickel=next(a for a in s.sites if a.element.name=='Ni')
        origin=np.array(list(s.cell.orthogonalize(nickel.fract)))
        rows=[];seen=set()
        for atom in s.sites:
            assert atom.occ==1.,'disorder/partial occupancy requires explicit handling'
            for op in s.spacegroup.operations():
                for shift in itertools.product(range(-1,2),repeat=3):
                    f=np.array(op.apply_to_xyz(list(atom.fract)))+shift
                    xyz=np.array(list(s.cell.orthogonalize(gemmi.Fractional(*f))))-origin
                    if np.linalg.norm(xyz)>9.:continue
                    key=(atom.element.name,*np.round(xyz,5))
                    if key in seen:continue
                    seen.add(key);rows.append((atom.element.name,xyz,atom.label,op.triplet(),shift))
        elements=[r[0] for r in rows];coords=np.array([r[1] for r in rows]);pt=Chem.GetPeriodicTable()
        cov=np.array([pt.GetRcovalent(e) for e in elements]);dist=np.linalg.norm(coords[:,None]-coords[None,:],axis=2)
        bonds=(dist>0.1)&(dist<1.25*(cov[:,None]+cov[None,:]))
        for i,e in enumerate(elements):
            if e=='Ni':
                bonds[i,:]=[(ej in ['P','Cl'] and 1.8<dist[i,j]<2.8) for j,ej in enumerate(elements)]
                bonds[:,i]=bonds[i,:]
        center=min((i for i,e in enumerate(elements) if e=='Ni'),key=lambda i:np.linalg.norm(coords[i]))
        component={center};queue=[center]
        while queue:
            i=queue.pop()
            for j in np.flatnonzero(bonds[i]):
                if j not in component:component.add(int(j));queue.append(int(j))
        indices=[center]+sorted(component-{center});e=[elements[i] for i in indices];r=coords[indices]
        assert Counter(e)==Counter({'Ni':1,'Cl':2,'P':2,'C':26,'H':24}),Counter(e)
        xyz=out/f'{code}.xyz';xyz.write_text(f'{len(e)}\nCOD {code}, symmetry expanded; riding H from deposit; no optimization\n'+''.join(f'{a} '+' '.join(f'{v:.12f}' for v in x)+'\n' for a,x in zip(e,r)))
        ps=[i for i,a in enumerate(e) if a=='P'];cls=[i for i,a in enumerate(e) if a=='Cl'];lig=[i for i,a in enumerate(e) if a not in ['Ni','Cl']]
        # Check the entire organic graph against dppe, including explicit H counts.
        rw=Chem.RWMol()
        for a in e:rw.AddAtom(Chem.Atom(a))
        for i,j in itertools.combinations(lig,2):
            if bonds[indices[i],indices[j]]:rw.AddBond(i,j,Chem.BondType.SINGLE)
        ref=Chem.AddHs(Chem.MolFromSmiles('P(CCP(c1ccccc1)c1ccccc1)(c1ccccc1)c1ccccc1'))
        mapping=match_fragment(rw.GetMol(),lig,ref);assert mapping is not None,'dppe graph mismatch'
        distances={a:[float(np.linalg.norm(r[i])) for i in (ps if a=='P' else cls)] for a in ['P','Cl']}
        reported=[]
        table=b.find(['_geom_bond_atom_site_label_1','_geom_bond_atom_site_label_2','_geom_bond_distance'])
        for row in table:
            if row[0].startswith('Ni') or row[1].startswith('Ni'):
                other=row[1] if row[0].startswith('Ni') else row[0]
                expected=gemmi.cif.as_number(row[2]);kind='Cl' if other.startswith('Cl') else 'P'
                error=min(abs(v-expected) for v in distances[kind]);assert error<0.002,(code,row,error)
                reported.append(dict(labels=list(row)[:2],reported_angstrom=expected,nearest_reconstructed_error=error))
        definition=dict(identity=f'COD:{code}:Ni(dppe)Cl2',metal_index=0,metal_element='Ni',formal_charge=0,multiplicity=1,
            oxidation_state=2,electronic_state_provenance='Ni(II) established by source; singlet is explicit new calculation hypothesis for square-planar d8, not crystallographic spin measurement',
            coordination_geometry='source approximately square planar; deviations calculated',origin='experimental',
            provenance='Davison et al. 2001 DOI 10.1107/S0108270101003961; COD '+code,
            ligands=[dict(identity='dppe',instance='L1',role='investigated',atom_indices=lig,donor_indices=ps)]+[dict(identity='chloride',instance=f'Cl{j+1}',role='ancillary',atom_indices=[i],donor_indices=[i]) for j,i in enumerate(cls)])
        record=dict(identity=definition['identity'],path=str(xyz.relative_to(ROOT)),sha256=sha(xyz),category='experimental',definition=definition,
            source_cif=str(path.relative_to(ROOT)),source_sha256=sha(path),atom_mapping=[dict(label=rows[i][2],symmetry=rows[i][3],translation=rows[i][4]) for i in indices],
            reference_to_original=mapping,donor_indices=ps,reported_bond_checks=reported,distances_angstrom=distances,
            temperature=b.find_value('_cell_measurement_temperature'),hydrogens='deposited riding calculated positions',minimum_certified=False)
        records.append(record)
    write_json(out/'registry.json',records);print(json.dumps([dict(identity=r['identity'],distances=r['distances_angstrom']) for r in records]))

if __name__=='__main__':main()
