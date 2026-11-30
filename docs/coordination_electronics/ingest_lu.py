"""Audit the original Lu workbook and map coordinate connectivity to its SMILES.

No workbook is rewritten. Coordinates are preserved in original atom order.
Generic PMC filenames are joined by element-labelled graph isomorphism, not order.
"""
from pathlib import Path
from collections import Counter
import argparse
import json
import math
import networkx as nx
import numpy as np
from openpyxl import load_workbook
from rdkit import Chem
from rdkit.Chem import rdDetermineBonds
from common import BASE, ROOT, DOC, sha, write_json, utc


def graph(mol, indices=None):
    indices = set(range(mol.GetNumAtoms()) if indices is None else indices)
    g = nx.Graph()
    for a in mol.GetAtoms():
        if a.GetIdx() in indices:
            g.add_node(a.GetIdx(), z=a.GetAtomicNum())
    for b in mol.GetBonds():
        a,c=b.GetBeginAtomIdx(),b.GetEndAtomIdx()
        if a in indices and c in indices:g.add_edge(a,c)
    return g


def read_xyz(path):
    lines=path.read_text().splitlines();n=int(lines[0]);assert len(lines[2:])==n
    rows=[l.split() for l in lines[2:]]
    return [r[0] for r in rows],np.array([[float(v) for v in r[1:]] for r in rows])


def match_fragment(molecule, fragment, reference):
    heavy=[i for i in fragment if molecule.GetAtomWithIdx(i).GetAtomicNum()!=1]
    ref_heavy=[a.GetIdx() for a in reference.GetAtoms() if a.GetAtomicNum()!=1]
    matcher=nx.algorithms.isomorphism.GraphMatcher(graph(reference,ref_heavy),graph(molecule,heavy),node_match=lambda a,b:a['z']==b['z'])
    if not matcher.is_isomorphic():return None
    mapping=dict(matcher.mapping)
    for a,b in list(mapping.items()):
        hs=sorted(n.GetIdx() for n in reference.GetAtomWithIdx(a).GetNeighbors() if n.GetAtomicNum()==1)
        ht=sorted(n.GetIdx() for n in molecule.GetAtomWithIdx(b).GetNeighbors() if n.GetAtomicNum()==1)
        if len(hs)!=len(ht):return None
        mapping.update(zip(hs,ht))
    if len(mapping)!=reference.GetNumAtoms() or set(mapping.values())!=set(fragment):return None
    if not nx.is_isomorphic(graph(reference),graph(molecule,fragment),node_match=lambda a,b:a['z']==b['z']):return None
    return mapping


def family(m):
    donor=next(a for a in m.GetAtoms() if a.GetAtomicNum()==15)
    # All source ligands are trialkyl. First-shell aryl/alkyl alone is one group;
    # retain a prospectively structure-defined branching/cyclic subdivision.
    types=[]
    for a in donor.GetNeighbors():
        degree=sum(n.GetAtomicNum()!=1 and n.GetAtomicNum()!=15 for n in a.GetNeighbors())
        types.append(('ring' if a.IsInRing() else 'chain')+str(degree))
    return '+'.join(sorted(types))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    out=parser.parse_args().output;out.mkdir(exist_ok=False)
    source=BASE/'sources/lu2022';book=source/'SC-013-D2SC00174H-s001.xlsx'
    w=load_workbook(book,data_only=True,read_only=True)
    ligands=[];references={}
    for row in w['Phosphine Descriptors'].iter_rows(min_row=3,max_row=19,values_only=True):
        name,smiles=row[:2];m=Chem.AddHs(Chem.MolFromSmiles(smiles));references[name]=m
        ligands.append(dict(identity=name,smiles=smiles,canonical_smiles=Chem.MolToSmiles(Chem.RemoveHs(m)),family=family(m),
            source_sheet='Phosphine Descriptors',source_electronic_surface_definition='SI p54: PdL2 0.01 au; PdL/L 0.004 au density isosurfaces; source ESPs are distinct from newly calculated charges/orbitals',
            source_descriptors=dict(zip(['PdL2_ESP_kjmol','PdL2_vbur','PdL_ESP_kjmol','PdL_vbur','L_ESP_kjmol','L_vbur'],row[2:8])),
            encoded_centers=Chem.FindMolChiralCenters(m,includeUnassigned=True)))
    records=[];rejected=[]
    for path in sorted(source.glob('*.xyz')):
        elements,coords=read_xyz(path)
        if 'P' not in elements or any(e not in {'H','C','P','Pd'} for e in elements):continue
        metals=[i for i,e in enumerate(elements) if e=='Pd'];keep=[i for i,e in enumerate(elements) if e!='Pd']
        if len(metals)>1:continue
        # Construct the graph container directly: RDKit's XYZ parser rejects
        # some valid scientific-notation tokens. Preserve parsed binary64 points.
        editable=Chem.RWMol();positions=Chem.Conformer(len(keep))
        for local,original in enumerate(keep):
            editable.AddAtom(Chem.Atom(elements[original]));positions.SetAtomPosition(local,coords[original])
        molecule=editable.GetMol();molecule.AddConformer(positions)
        rdDetermineBonds.DetermineConnectivity(molecule,useHueckel=False,covFactor=1.3,useVdw=True)
        fragments=Chem.GetMolFrags(molecule)
        mapped=[];failure=None
        for fragment in fragments:
            matches=[]
            for name,ref in references.items():
                if len(fragment)!=ref.GetNumAtoms():continue
                mapping=match_fragment(molecule,fragment,ref)
                if mapping is not None:matches.append((name,mapping))
            if len(matches)!=1:
                failure=f'fragment has {len(matches)} reference graph matches';break
            name,mapping=matches[0];ref=references[name]
            original_mapping={a:keep[b] for a,b in mapping.items()}
            conf=Chem.Conformer(ref.GetNumAtoms())
            for i,j in original_mapping.items():conf.SetAtomPosition(i,coords[j])
            assigned=Chem.Mol(ref);assigned.RemoveAllConformers();assigned.AddConformer(conf)
            Chem.AssignAtomChiralTagsFromStructure(assigned,replaceExistingTags=True)
            Chem.AssignStereochemistry(assigned,cleanIt=True,force=True)
            expected=dict(Chem.FindMolChiralCenters(ref,includeUnassigned=True))
            actual=dict(Chem.FindMolChiralCenters(assigned,includeUnassigned=True))
            conflicts={i:[v,actual.get(i)] for i,v in expected.items() if v!='?' and actual.get(i)!=v}
            donor=next(a.GetIdx() for a in ref.GetAtoms() if a.GetAtomicNum()==15)
            neighbors=sorted(n.GetIdx() for n in ref.GetAtomWithIdx(donor).GetNeighbors())
            mapped.append(dict(identity=name,instance=f'L{len(mapped)+1}',role='investigated',atom_indices=sorted(keep[i] for i in fragment),
                donor_indices=[original_mapping[donor]],reference_to_original={str(i):j for i,j in sorted(original_mapping.items())},
                donor_neighbors=[original_mapping[i] for i in neighbors],stereo_expected=expected,stereo_from_geometry=actual,stereo_conflicts=conflicts))
        if failure or len({l['identity'] for l in mapped})!=1:
            rejected.append(dict(path=str(path.relative_to(ROOT)),reason=failure or 'different ligand identities'));continue
        nlig=len(mapped);rep='free' if not metals else 'PdL' if nlig==1 else 'PdL2' if nlig==2 else 'unsupported'
        if rep=='unsupported':rejected.append(dict(path=str(path.relative_to(ROOT)),reason='unsupported ligand count'));continue
        identity=mapped[0]['identity'];states=sum(Chem.GetPeriodicTable().GetAtomicNumber(e) for e in elements)
        assert states%2==0
        definition=None
        if metals:
            definition=dict(identity=f'Lu2022:{identity}:{rep}',metal_index=metals[0],metal_element='Pd',formal_charge=0,multiplicity=1,
                oxidation_state=0,electronic_state_provenance='Neutral Pd(0), d10, closed-shell singlet adopted for new calculations; source SI does not explicitly print multiplicity',
                coordination_geometry='one P donor' if nlig==1 else 'two P donors; measured angle reported separately',origin='published_computation',
                provenance='Lu et al. DOI 10.1039/D2SC00174H, SI p54 and Data S2; PMC archive, not original crystallographic coordinates',
                ligands=[{k:l[k] for k in ['identity','instance','role','atom_indices','donor_indices']} for l in mapped])
        records.append(dict(identity=identity,representation=rep,path=str(path.relative_to(ROOT)),sha256=sha(path),atoms=len(elements),
            atomic_numbers=[Chem.GetPeriodicTable().GetAtomicNumber(e) for e in elements],atom_labels=[f'a{i}' for i in range(len(elements))],
            mappings=mapped,definition=definition,source_reported_multiplicity=None,calculation_charge=0,calculation_multiplicity=1,
            category='published_computation',method_as_printed='B3LYP/def-TVZPD; Pd LANL2DZ ECP (source spelling retained)',
            solvent='not stated for these optimizations',source_convergence='optimized coordinates distributed; original logs/frequencies not in archive',
            admitted=not any(l['stereo_conflicts'] for l in mapped)))
    assert len(records)==51,(len(records),rejected)
    by_key={(r['identity'],r['representation']):r for r in records};assert len(by_key)==51
    # Original response table, not the author-selected model/outlier panel.
    s=w['Sonogashira Rates'];observations=[];missing=[];formula_checks=[]
    for row in range(3,s.max_row+1):
        if s.cell(row,1).value not in [1,2]:continue
        for col in range(4,38,2):
            name=s.cell(1,col).value;rate=s.cell(row,col).value;lnrate=s.cell(row,col+1).value
            entry=dict(observation_id=f'Lu2022:r{row}:c{col}',ligand=name,substrate=s.cell(row,2).value,
                substrate_smiles=s.cell(row,3).value,source_set=int(s.cell(row,1).value),source_cell=s.cell(row,col).coordinate,
                source_sheet=s.title,rate=rate,ln_rate=lnrate,rate_unit='source kobs scale; original kinetic references required for physical-unit interpretation')
            if rate is None or rate=='':missing.append(entry);continue
            assert isinstance(rate,(int,float)) and rate>0,entry
            assert abs(math.log(rate)-lnrate)<1e-12,entry
            assert name in references
            observations.append(entry)
    # Source substrate covariate is fixed in the source, not fitted to these rates.
    substrate=[]
    for row in w['Sonogashira Subst Descriptors'].iter_rows(min_row=2,values_only=True):
        if row[0] not in [1,2]:continue
        substrate.append(dict(source_set=row[0],name=row[1],smiles=row[2],published_predicted_oa_kjmol=row[3],
            source_features=list(row[4:8])))
    write_json(out/'ligands.json',ligands);write_json(out/'structures.json',records)
    write_json(out/'observations.json',observations);write_json(out/'missing.json',missing)
    write_json(out/'substrates.json',substrate);write_json(out/'rejected_structures.json',rejected)
    write_json(out/'manifest.json',dict(created_utc=utc(),source_sha256=sha(book),controller_sha256=sha(Path(__file__)),
        structures=len(records),observations=len(observations),missing_cells=len(missing),families=dict(Counter(l['family'] for l in ligands)),
        formula_check='Every populated ln(k) recomputed independently from positive rate and compared within 1e-12',
        limits=['published closed-shell geometry assumptions, not active species proof','source def-TVZPD spelling retained; no silent basis correction','absolute experimental stereo not established','source rate units require primary kinetic source verification'],
        files={p.name:sha(p) for p in out.glob('*.json')}))
    print(json.dumps(dict(structures=len(records),observations=len(observations),families=dict(Counter(l['family'] for l in ligands)),rejected=len(rejected))),flush=True)


if __name__=='__main__':main()
