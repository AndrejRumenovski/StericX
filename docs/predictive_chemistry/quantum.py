"""Auditable GFN2-xTB preparation. Graph/stereo checks never inspect outcomes."""
import argparse
import json
import re
from pathlib import Path
import numpy as np
from rdkit import Chem, rdBase
from rdkit.Chem import AllChem, rdMolAlign, rdMolTransforms, rdDetermineBonds
from common import ROOT, BASE, DOC, sha, utc, write_json, run_logged

XTB = ROOT / '.stericx/tools/xtb-6.4.0/bin/xtb'
XTB_ENV = {'OMP_NUM_THREADS':'1', 'MKL_NUM_THREADS':'1', 'OPENBLAS_NUM_THREADS':'1',
           'XTBPATH':str(XTB.parents[1] / 'share/xtb'), 'OMP_STACKSIZE':'256M'}


def stereo_signature(mol):
    """Mapped signed volumes and biaryl sectors; not absolute axial assignments."""
    xyz = mol.GetConformer().GetPositions()
    result = {}
    for a in mol.GetAtoms():
        ns = sorted(n.GetIdx() for n in a.GetNeighbors())
        if (a.GetAtomicNum() == 15 and len(ns) == 3) or (
                a.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED and len(ns) >= 3):
            vectors = xyz[ns[:3]] - (xyz[ns[3]] if len(ns) == 4 else xyz[a.GetIdx()])
            result[f'center:{a.GetIdx()}'] = float(np.linalg.det(vectors))
    # Use bond orders, not aromatic flags that can obscure phosphoramidite axes.
    for b in mol.GetBonds():
        i,j = b.GetBeginAtomIdx(),b.GetEndAtomIdx()
        if b.GetBondType() == Chem.BondType.SINGLE and b.IsInRing():
            if all(mol.GetAtomWithIdx(k).GetAtomicNum()==6 and
                   any(v.GetBondType() in (Chem.BondType.DOUBLE,Chem.BondType.AROMATIC)
                       for v in mol.GetAtomWithIdx(k).GetBonds()) for k in (i,j)):
                a = min(n.GetIdx() for n in mol.GetAtomWithIdx(i).GetNeighbors() if n.GetIdx()!=j)
                d = min(n.GetIdx() for n in mol.GetAtomWithIdx(j).GetNeighbors() if n.GetIdx()!=i)
                result[f'axis:{a}:{i}:{j}:{d}'] = float(np.sin(rdMolTransforms.GetDihedralRad(mol.GetConformer(),a,i,j,d)))
    return result


def graph_edges(mol):
    return {tuple(sorted((b.GetBeginAtomIdx(),b.GetEndAtomIdx()))) for b in mol.GetBonds()}


def geometry_audit(original, optimized):
    before, after = stereo_signature(original),stereo_signature(optimized)
    flips = [key for key in before if before[key]*after[key]<=0]
    inferred = Chem.MolFromXYZBlock(Chem.MolToXYZBlock(optimized))
    rdDetermineBonds.DetermineConnectivity(inferred, useVdw=True, covFactor=1.3)
    missing = sorted(graph_edges(original)-graph_edges(inferred))
    extra = sorted(graph_edges(inferred)-graph_edges(original))
    rms = rdMolAlign.GetBestRMS(Chem.RemoveHs(Chem.Mol(optimized)),Chem.RemoveHs(Chem.Mol(original)))
    return dict(mapped_stereo_before=before,mapped_stereo_after=after,stereo_flips=flips,
                missing_inferred_bonds=missing,extra_inferred_bonds=extra,
                heavy_atom_rms_angstrom=float(rms),accepted=not(flips or missing or extra),
                limitation='Connectivity inferred with 1.3 covalent-radius cutoff; mapped relative stereo, not an absolute experimental assignment.')


def optimize(q, item, out, solvent=None):
    work = out / q['id'] / item['identifier'].replace(':','_')
    work.mkdir(parents=True,exist_ok=False)
    source = ROOT / item['path']
    mol = Chem.MolFromMolFile(str(source),removeHs=False)
    if mol is None:
        raise ValueError(source)
    charge = Chem.GetFormalCharge(mol)
    electrons = sum(a.GetAtomicNum() for a in mol.GetAtoms())-charge
    if charge != 0 or electrons%2:
        raise ValueError('This protocol admits verified neutral closed-shell molecules only')
    (work/'input.xyz').write_text(Chem.MolToXYZBlock(mol))
    command = [str(XTB),'input.xyz','--gfn','2','--chrg','0','--uhf','0',
               '--opt','tight','--cycles','250','--iterations','250']
    if solvent:
        command += ['--alpb',solvent]
    run = run_logged(command,work/'logs',timeout=900,env=XTB_ENV,cwd=work)
    log = (work/'logs/stdout.txt').read_text()
    row = dict(ligand_id=q['ligand_id'],lane=q['lane'],identifier=item['identifier'],
               input_path=item['path'],input_sha256=sha(source),method='GFN2-xTB',
               software='xTB 6.4.0',binary_sha256=sha(XTB),charge=0,multiplicity=1,
               solvent=solvent or 'gas',energy_unit='hartree',basis='GFN2-xTB parameterized minimal basis',
               optimization='tight: dE 1e-6 Eh, gradient norm 8e-4 Eh/bohr; max 250 cycles',
               electronic_temperature_K=300,thermochemical_temperature_K=None,
               frequency_analysis=False,run=run,converged=False,accepted=False)
    energies = re.findall(r'TOTAL ENERGY\s+([-+0-9.]+)\s+Eh',log)
    row['printed_total_energies_hartree'] = list(map(float,energies))
    row['converged'] = (run.get('returncode')==0 and 'GEOMETRY OPTIMIZATION CONVERGED' in log
                        and (work/'xtbopt.xyz').exists())
    if row['converged']:
        xyz = Chem.MolFromXYZFile(str(work/'xtbopt.xyz'))
        assert [a.GetSymbol() for a in xyz.GetAtoms()]==[a.GetSymbol() for a in mol.GetAtoms()]
        optimized = Chem.Mol(mol)
        optimized.RemoveAllConformers()
        optimized.AddConformer(xyz.GetConformer(),assignId=True)
        target=work/'optimized.sdf'
        target.write_text(Chem.MolToMolBlock(optimized)+'\n$$$$\n')
        saved=Chem.MolFromMolFile(str(target),removeHs=False)
        row['geometry_audit']=geometry_audit(mol,saved)
        row['accepted']=row['geometry_audit']['accepted']
        row['optimized_path']=str(target.relative_to(ROOT))
        row['optimized_sha256']=sha(target)
        row['energy_hartree']=float((work/'xtbopt.xyz').read_text().splitlines()[1].split('energy:')[1].split()[0])
        row['energy_geometry']='Full-precision xtbopt.xyz; descriptors use explicitly rounded 4-decimal SDF'
        row['coordinate_rounding_max_A']=float(np.max(np.abs(saved.GetConformer().GetPositions()-xyz.GetConformer().GetPositions())))
        props=AllChem.MMFFGetMoleculeProperties(saved,mmffVariant='MMFF94')
        row['mmff94_at_xtb_geometry_kcal_mol']=float(AllChem.MMFFGetMoleculeForceField(saved,props).CalcEnergy()) if props else None
    write_json(work/'result.json',row,exclusive=True)
    return row


def historical_requests():
    base=ROOT/'.stericx/experimental_validation'
    generated=json.loads((base/'generated_v2/requests.json').read_text())
    published=json.loads((base/'chemistry_preparation/requests.json').read_text())
    jobs=[]
    for mid in [401,1058,2063,723,785,2062]:
        q=next(q for q in generated if q['id']==f'generated_{mid}_20261124')
        jobs.append({**q,'files':sorted(q['files'],key=lambda f:(f['energy']['value'],f['identifier']))[:3]})
        q=next(q for q in published if q['ligand_id']==mid)
        jobs.append({**q,'files':q['files'][:1]})
    return jobs


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--requests',type=Path)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--solvent')
    a=p.parse_args()
    a.output=a.output.resolve()
    a.output.mkdir(parents=True,exist_ok=False)
    jobs=json.loads(a.requests.read_text()) if a.requests else historical_requests()
    write_json(a.output/'requests.json',jobs,exclusive=True)
    write_json(a.output/'selection_lock.json',dict(created_utc=utc(),requests_sha256=sha(a.output/'requests.json'),
               controller_sha256=sha(Path(__file__)),rdkit_version=rdBase.rdkitVersion),exclusive=True)
    results=[]
    for q in jobs:
        for item in q['files']:
            row=optimize(q,item,a.output,a.solvent)
            results.append(row)
            print(q['id'],item['identifier'],'converged',row['converged'],'accepted',row['accepted'],flush=True)
            write_json(a.output/'results.json',dict(complete=False,records=results))
    write_json(a.output/'results.json',dict(complete=True,records=results))


if __name__=='__main__':
    main()
