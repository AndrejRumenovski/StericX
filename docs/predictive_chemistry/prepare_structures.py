"""Outcome-independent graph, mapping, stereo, family and descriptor requests."""
import json
from collections import Counter
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem, rdMolDescriptors
from common import BASE, ROOT, sha, write_json
from ingest import source_workbook, canonical


def family(m):
    p=next(a for a in m.GetAtoms() if a.GetAtomicNum()==15)
    labels=[]
    for a in p.GetNeighbors():
        labels.append(a.GetSymbol()+('_aryl' if a.GetIsAromatic() else '_alkyl') if a.GetAtomicNum()==6 else a.GetSymbol())
    return 'P('+','.join(sorted(labels))+')'


def signature(m):
    return ([a.GetSymbol() for a in m.GetAtoms()],sorted((min(b.GetBeginAtomIdx(),b.GetEndAtomIdx()),
        max(b.GetBeginAtomIdx(),b.GetEndAtomIdx()),str(b.GetBondType())) for b in m.GetBonds()))


def audit(mid, workbook):
    directory=BASE/f'sources/structures/{mid}'
    meta=json.loads((directory/'molecule.json').read_text())
    source=Chem.MolFromSmiles(meta['smiles']); assert source is not None
    archived=Chem.MolFromSmiles(workbook[mid]['smiles'])
    assert Chem.MolToSmiles(source)==Chem.MolToSmiles(archived)
    paths=sorted(directory.glob('*.sdf'),key=lambda p:int(p.stem))
    assert len(paths)==len(meta['conformers_id'])
    reference=Chem.MolFromMolFile(str(paths[0]),removeHs=False)
    donor=next(a.GetIdx() for a in source.GetAtoms() if a.GetAtomicNum()==15)
    neighbors=sorted(n.GetIdx() for n in source.GetAtomWithIdx(donor).GetNeighbors())
    expected_p=dict(Chem.FindMolChiralCenters(source,includeUnassigned=True)).get(donor)
    sign=None;dets=[]
    if expected_p in ('R','S'):
        embedded=Chem.AddHs(source);options=AllChem.ETKDGv3();options.randomSeed=20261129;options.numThreads=1
        confs=list(AllChem.EmbedMultipleConfs(embedded,10,options))
        for cid in confs:
            xyz=embedded.GetConformer(cid).GetPositions()
            dets.append(float(np.linalg.det(xyz[neighbors]-xyz[donor])))
        assert len(confs)==10 and len(set(np.sign(dets)))==1
        sign=np.sign(dets[0])
    records=[]
    for path in paths:
        m=Chem.MolFromMolFile(str(path),removeHs=False);assert m is not None
        xyz=m.GetConformer().GetPositions()
        match=m.GetSubstructMatch(source)
        if len(match)!=source.GetNumAtoms():
            records.append(dict(identifier=f'KRAKEN:{mid}:{path.stem}',path=str(path.relative_to(ROOT)),sha256=sha(path),
                accepted=False,error='Source graph does not map to exported geometry',export_smiles=Chem.MolToSmiles(Chem.RemoveHs(m))))
            continue
        pdet=float(np.linalg.det(xyz[[match[n] for n in neighbors]]-xyz[match[donor]]))
        graph=canonical(Chem.MolToSmiles(m))==canonical(meta['smiles'])
        order=signature(m)==signature(reference)
        charge=Chem.GetFormalCharge(m);fragments=len(Chem.GetMolFrags(m))
        formula=rdMolDescriptors.CalcMolFormula(m)
        formula_match=formula==rdMolDescriptors.CalcMolFormula(source)
        donor_ok=sum(a.GetAtomicNum()==15 for a in m.GetAtoms())==1 and len(neighbors)==3
        p_match=sign is None or np.sign(pdet)==sign
        # Source encoded non-P tetrahedral centers are tested through graph mapping.
        Chem.AssignStereochemistryFrom3D(m,replaceExistingTags=True)
        expected=dict(Chem.FindMolChiralCenters(source,includeUnassigned=True))
        observed=dict(Chem.FindMolChiralCenters(m,includeUnassigned=True))
        other_mismatch=[i for i,v in expected.items() if i!=donor and v in ('R','S') and observed.get(match[i])!=v]
        accepted=bool(graph and charge==0 and fragments==1 and formula_match and donor_ok and p_match and not other_mismatch)
        records.append(dict(identifier=f'KRAKEN:{mid}:{path.stem}',path=str(path.relative_to(ROOT)),sha256=sha(path),
            graph_matches=graph,ordered_graph_matches=order,formal_charge=charge,fragments=fragments,formula=formula,
            protonation_formula_matches=formula_match,donor_index=match[donor],neighbors=[match[n] for n in neighbors],source_to_export_mapping=list(match),metal_coordination='free ligand; virtual center only',
            source_p_label=expected_p,p_determinant=pdet,p_matches_encoded_source=bool(p_match),
            other_encoded_center_mismatches=other_mismatch,accepted=accepted))
    return dict(ligand_id=mid,source_smiles=meta['smiles'],archive_api_isomeric_smiles_match=True,
        source_p_reference_determinants=dets,heavy_atoms=source.GetNumHeavyAtoms(),
        family=family(source),status='Conflicting' if any(not r['accepted'] for r in records) else 'Partially verified',
        limitation='Connectivity, protonation and encoded tetrahedral stereo checked; absolute axial chirality and experimental-bottle identity not independently certified.',
        records=records)


def main():
    out=BASE/'structure_audit_v2';out.mkdir(exist_ok=False)
    observations=json.loads((BASE/'ingestion_v2/observations.json').read_text())
    ids=sorted({r['ligand_id'] for r in observations if r['ligand_id'] is not None})
    workbook=source_workbook();rows=[];requests=[]
    for mid in ids:
        row=audit(mid,workbook);rows.append(row)
        # Complete original lanes are retained even if excluded from verified models.
        requests.append(dict(id=f'published_{mid}',ligand_id=mid,lane='published_original',certified=True,
            files=[dict(path=r['path'],identifier=r['identifier'],energy=None) for r in row['records']]))
        print(mid,len(row['records']),row['status'],flush=True)
    write_json(out/'audit.json',rows,exclusive=True)
    write_json(out/'requests.json',requests,exclusive=True)
    write_json(out/'summary.json',dict(ligands=len(rows),conformers=sum(len(r['records']) for r in rows),
        statuses=dict(Counter(r['status'] for r in rows)),families=dict(Counter(r['family'] for r in rows))),exclusive=True)
    eligible=sorted([r for r in rows if r['status']!='Conflicting'],key=lambda r:(r['heavy_atoms'],r['ligand_id']))
    development_ids={r['ligand_id'] for r in observations if r['dataset']=='Niemeyer2016_Suzuki_author'}
    development=[r for r in eligible if r['ligand_id'] in development_ids]
    selected=development[:3]+development[-3:]
    write_json(out/'quantum_selection.json',dict(rule='three smallest and three largest eligible older development structures; heavy atom count, ID tie-break',
        subset=[dict(ligand_id=r['ligand_id'],heavy_atoms=r['heavy_atoms']) for r in selected],
        high_accuracy=[r['ligand_id'] for r in eligible[:3]],selected_without_outcome_values=True),exclusive=True)
    high=[{**q,'id':q['id']+'_tight','tolerance':.005,'files':q['files'][:1]} for q in requests if q['ligand_id'] in [r['ligand_id'] for r in eligible[:3]]]
    write_json(out/'high_accuracy_requests.json',high,exclusive=True)


if __name__=='__main__':main()
