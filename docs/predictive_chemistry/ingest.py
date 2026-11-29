"""Normalize primary SI tables without merging endpoints or inventing missing data."""
import csv
import json
import re
from pathlib import Path
from collections import Counter
from rdkit import Chem
from common import ROOT, BASE, DOC, sha, write_json


def canonical(smiles):
    mol=Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(smiles)
    return Chem.MolToSmiles(mol,isomericSmiles=False)


def source_workbook():
    x=json.loads((BASE/'sources/kraken_workbook_rows.json').read_text())
    return {int(r[0]):dict(zip(x['headers'],r)) for r in x['rows'] if r[0] is not None}


def phosphine(*substituents):
    return 'P('+substituents[0]+')('+substituents[1]+')'+substituents[2]


def nchem_structures():
    ph='c1ccccc1'; cy='C1CCCCC1'; ad='C12CC3CC(CC(C3)C1)C2'
    groups={1:['CC']*3,2:['C(C)C']*3,3:['C(C)(C)C']*3,4:['CCCC']*3,
            5:[cy]*3,6:['C1CCCC1']*3,7:['Cc1ccccc1']*3,8:[ph]*3,
            9:['c1ccccc1OC']*3,10:['c1ccccc1C']*3,11:['c1cccc(C)c1']*3,
            12:['c1ccc(OC)cc1']*3,13:['c1ccc(C)cc1']*3,14:['c1ccc(F)cc1']*3,
            15:['C',ph,ph],16:['CC',ph,ph],17:['C(C)(C)C',ph,ph],
            18:['C','C',ph],19:['C(C)(C)C','C(C)(C)C',ph],20:[cy,cy,'c1ccccc1C'],
            21:[cy,cy,'c1ccc(N(C)C)cc1'],27:['C(C)C','C(C)C','C(C)(C)C'],
            28:['Cc1ccccc1',ad,ad],29:['CCCC',ad,ad],30:[cy,cy,'CC'],31:[cy,cy,ph],
            32:['CCC']*3,33:['C(C)(C)C','C(C)(C)C','c1ccc(C(F)(F)F)cc1'],
            35:['CC','CC',ph],36:['CC=C',ph,ph],37:['C(C)C',ph,ph],
            38:[ph,ph,'c1ccc(C=C)cc1']}
    workbook=source_workbook()
    index={}
    for mid,r in workbook.items():
        try:index.setdefault(canonical(r['smiles']),[]).append(mid)
        except ValueError:pass
    rows=[]
    # Named biaryl ligands are directly cross-referenced in PHOSS Table S1.
    known={22:42,23:5,24:3,25:4,26:1,34:39}
    for nid in range(1,39):
        smiles=phosphine(*groups[nid]) if nid in groups else None
        matches=index.get(canonical(smiles),[]) if smiles else []
        if nid in known:
            matches=[known[nid]];smiles=workbook[known[nid]]['smiles']
        rows.append(dict(source_id=nid,smiles=smiles,kraken_candidates=matches,
                         kraken_id=matches[0] if len(matches)==1 else None,
                         mapping_basis='SI Table S1 substituent names + graph equality to original Kraken workbook' if smiles
                         else 'unresolved: source structure drawing must be verified',
                         source_location='10.1038/nchem.2501 SI pp S3-S9'))
    return rows


def phoss_rows():
    path=BASE/'sources/phoss_si.txt'
    pages=path.read_text().split('\f')
    rows=[]
    for page_no in (9,10):
        for line in pages[page_no-1].splitlines():
            match=re.match(r'^\s*(\d+)\s+(\S.*)',line)
            if not match:continue
            mid=int(match[1]); numbers=list(re.finditer(r'\d+\.\d+',line))
            numbers=[v for v in numbers if v.start()>45]
            # Poppler's layout uses different horizontal scales on these two pages.
            centers=[60,70,80,91] if page_no==9 else [58,69,79,91]
            values={}
            for token in numbers:
                c=(token.start()+token.end()-1)/2
                key='ABCD'[min(range(4),key=lambda j:abs(centers[j]-c))]
                if key in values:raise ValueError(('ambiguous column',line))
                values[key]=float(token[0])
            name=line[match.start(2):min(t.start() for t in numbers)].strip() if numbers else match[2]
            for case in 'ABCD':
                value=values.get(case)
                rows.append(dict(dataset=f'PHOSS_{case}',observation_id=f'PHOSS:{case}:{mid}',
                    ligand_id=mid,ligand_name=name,endpoint='source_assay_yield_percent',value=value,
                    unit='percentage_points',status='measured' if value is not None else 'missing',
                    missing_reason=None if value is not None else 'blank source cell',
                    temperature_K={'A':None,'B':None,'C':383.15,'D':393.15}[case],
                    reaction_family={'A':'historical_Science2021','B':'historical_Science2021',
                                     'C':'Suzuki_2-bromomesitylene','D':'Buchwald_Hartwig_2-aminobenzimidazole'}[case],
                    source_doi='10.1021/acscatal.2c01970',source_location=f'SI Table S1 p S{page_no}',
                    source_sha256=sha(BASE/'sources/phoss_si.pdf'),
                    uncertainty=None,rounding_half_width=0.05,
                    independence='previously inspected Science2021 reuse' if case in 'AB' else 'new publication dataset; outcomes seen during curation',
                    conditions={'C':'4 mol% Pd; 8 mol% ligand; K3PO4; toluene; 110 C; 20 h',
                                'D':'0.1 mol% Pd2(dba)3; 0.5 mol% ligand; K3PO4; tBuOH; 120 C; 20 h'}.get(case,'see original Science2021 SI'),
                    measurement='Source calls this assay yield; C uses LC area-derived conversion formula. Not isolated yield.'))
    assert len({r['ligand_id'] for r in rows})==len(rows)//4
    return rows


def nchem_rows(mappings):
    pages=(BASE/'sources/sigman2016_si.txt').read_text().split('\f')
    mapping={r['source_id']:r for r in mappings};rows=[]
    # Published modeling table is retained as an author-derived response lane.
    # It differs from replicate means in S7; both are retained, never conflated.
    for page_no in (29,30):
        for line in pages[page_no-1].splitlines():
            t=line.split()
            if len(t)==7 and t[0].isdigit():
                nid=int(t[0]);values=list(map(float,t[1:]));assert 1<=nid<=38
                rows.append(dict(dataset='Niemeyer2016_Suzuki_author',observation_id=f'N2016:SMC:{nid}',
                    ligand_id=mapping[nid]['kraken_id'],source_ligand_id=nid,
                    endpoint='author_apparent_delta_delta_G',value=values[0],unit='kcal/mol',status='measured_derived',
                    temperature_K=None,temperature_description='room temperature; numeric T not verified',
                    reaction_family='Suzuki_chlorophenyl_triflate',source_doi='10.1038/nchem.2501',
                    source_location=f'SI Table S11 p S{page_no}; author modeling response, differs from S7 averages',
                    source_sha256=sha(BASE/'sources/sigman2016_si_actual.pdf'),
                    uncertainty=None,rounding_half_width=.005,conditions='THF; KF; Pd2(dba)3; 24 h; room temperature',
                    independence='newly curated, retrospective; historical publication model selection',
                    measurement='Published apparent free-energy difference; no new conversion with invented temperature'))
    assert len(rows)==37
    # Regioselectivity replicates for the distinct Heck reaction.
    for page_no in (45,46):
        for line in pages[page_no-1].splitlines():
            t=line.split()
            if len(t)>=8 and t[0].isdigit():
                try:nid=int(t[0]); reps=[float(t[k]) for k in (1,3,5)];mean=float(t[7])
                except ValueError:continue
                assert 1<=nid<=26
                rows.append(dict(dataset='Niemeyer2016_Heck',observation_id=f'N2016:Heck:{nid}',
                    ligand_id=mapping[nid]['kraken_id'],source_ligand_id=nid,
                    endpoint='author_apparent_regio_delta_delta_G',value=mean,unit='kcal/mol',status='measured_derived',
                    temperature_K=363.15,reaction_family='Heck_butyl_vinyl_ether',source_doi='10.1038/nchem.2501',
                    source_location=f'SI Table S13 p S{page_no}',source_sha256=sha(BASE/'sources/sigman2016_si_actual.pdf'),
                    replicates=reps,replicate_count=3,conditions='Pd(OAc)2 2 mol%; ligand 5 mol%; DMA; DIPEA; 90 C; 24 h',
                    independence='newly curated retrospective',rounding_half_width=.0005,
                    measurement='GC product ratio, author-derived energy; 1,1-/1,2- convention'))
    return rows


def main():
    out=BASE/'ingestion_v2';out.mkdir(parents=True,exist_ok=False)
    mappings=nchem_structures();rows=phoss_rows()+nchem_rows(mappings)
    write_json(out/'nchem_structure_mapping.json',mappings,exclusive=True)
    write_json(out/'observations.json',rows,exclusive=True)
    summary=dict(rows_including_missing=len(rows),measured_by_dataset=dict(Counter(r['dataset'] for r in rows if r['value'] is not None)),
                 unique_mapped_ligands=len({r['ligand_id'] for r in rows if r['ligand_id'] is not None}),
                 missing_by_dataset=dict(Counter(r['dataset'] for r in rows if r['value'] is None)),
                 unmapped_nchem=[r['source_id'] for r in mappings if r['kraken_id'] is None])
    write_json(out/'summary.json',summary,exclusive=True)
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
