"""Matched energy lanes after post-xTB duplicate removal; all states retained in audit."""
import json
from collections import defaultdict
from rdkit import Chem
from rdkit.Chem import rdMolAlign
from common import BASE,ROOT,write_json


def main():
    out=BASE/'quantum_analysis_inputs_v1';out.mkdir(exist_ok=False)
    requests=[];audit=[]
    for directory in ['quantum_historical_v2','quantum_new_v1','quantum_solvent_v1']:
        result=json.loads((BASE/directory/'results.json').read_text());assert result['complete']
        groups=defaultdict(list)
        for r in result['records']:groups[(r['ligand_id'],r['lane'])].append(r)
        for (mid,lane),rows in groups.items():
            retained=[]
            for r in sorted(rows,key=lambda r:(r.get('energy_hartree',float('inf')),r['identifier'])):
                record=dict(source_directory=directory,ligand_id=mid,identifier=r['identifier'],accepted=r['accepted'],duplicate_of=None)
                if r['accepted']:
                    m=Chem.MolFromMolFile(str(ROOT/r['optimized_path']),removeHs=False)
                    rms=[float(rdMolAlign.GetBestRMS(Chem.RemoveHs(Chem.Mol(m)),Chem.RemoveHs(Chem.Mol(n)))) for _,n in retained]
                    if rms and min(rms)<.25:record['duplicate_of']=retained[rms.index(min(rms))][0]['identifier']
                    else:retained.append((r,m))
                    record['minimum_rms_to_retained_A']=min(rms) if rms else None
                audit.append(record)
            for kind in ['xtb','mmff_same_geometry']:
                files=[]
                for r,_ in retained:
                    value=r['energy_hartree'] if kind=='xtb' else r['mmff94_at_xtb_geometry_kcal_mol']
                    if value is None:continue
                    files.append(dict(path=r['optimized_path'],identifier=r['identifier'],energy=dict(value=value,
                        unit='hartree' if kind=='xtb' else 'kcal_mol',kind='electronic' if kind=='xtb' else 'force_field',
                        model=f"{kind} on xTB geometries; {r['solvent']}; no entropy; distinct states degeneracy one",
                        provenance=r['optimized_path'],temperature_k=None,degeneracy=1)))
                requests.append(dict(id=f'{directory}_{lane}_{mid}_{kind}',ligand_id=mid,
                    lane=f'{directory}:{lane}:{kind}',certified=True,files=files,duplicate_rule='symmetry-aware heavy RMS <0.25 A, energy-sorted; topology/relative stereo already checked'))
    write_json(out/'requests.json',requests,exclusive=True);write_json(out/'deduplication.json',audit,exclusive=True)


if __name__=='__main__':main()
