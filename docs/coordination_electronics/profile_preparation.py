"""Replay deterministic conformer generation and explicit Pd placement separately."""
import json,time,resource
from pathlib import Path
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem
from common import ROOT,BASE,write_json,sha
from ingest_lu import read_xyz

def main():
    out=BASE/'preparation_profile_v1';out.mkdir(exist_ok=False)
    ligands={r['identity']:r for r in json.loads((BASE/'lu_ingestion_v2/ligands.json').read_text())}
    sources=sorted([r for r in json.loads((BASE/'lu_ingestion_v2/structures.json').read_text()) if r['representation']=='PdL' and r['identity']!='P(sBu)3'],key=lambda r:r['identity'])
    rows=[]
    for number,r in enumerate(sources):
        start=time.perf_counter();cpu=time.process_time();mol=Chem.AddHs(Chem.MolFromSmiles(ligands[r['identity']]['smiles']));es,initial=read_xyz(ROOT/r['path']);preparse=time.perf_counter()-start
        params=AllChem.ETKDGv3();params.randomSeed=20261130+number;params.numThreads=1;params.enforceChirality=True;params.pruneRmsThresh=-1.
        start=time.perf_counter();ids=list(AllChem.EmbedMultipleConfs(mol,numConfs=3,params=params));generation=time.perf_counter()-start
        start=time.perf_counter();mapping=r['mappings'][0];metal=r['definition']['metal_index'];donor=mapping['donor_indices'][0];distance=np.linalg.norm(initial[metal]-initial[donor]);maximum=0.
        for ci in ids:
            coords=initial.copy();conf=mol.GetConformer(ci)
            for a,b in mapping['reference_to_original'].items():coords[b]=conf.GetAtomPosition(int(a))
            v=coords[mapping['donor_neighbors']]-coords[donor];direction=-np.sum(v/np.linalg.norm(v,axis=1)[:,None],axis=0);coords[metal]=coords[donor]+distance*direction/np.linalg.norm(direction)
            reference=BASE/f'coordinated_ensembles_v1/{number:02d}_{ci}/input.xyz';_,expected=read_xyz(reference);error=float(np.max(abs(coords-expected)));assert error<1e-10;maximum=max(maximum,error)
        placement=time.perf_counter()-start
        rows.append(dict(ligand=r['identity'],states=len(ids),input_parse_s=preparse,conformer_generation_s=generation,placement_and_coordinate_verification_s=placement,process_cpu_s=time.process_time()-cpu,coordinate_max_error_angstrom=maximum))
    write_json(out/'results.json',rows);write_json(out/'receipt.json',dict(controller_sha256=sha(Path(__file__)),scope='ordinary-load diagnostic; input parse + ETKDG + explicit metal placement separately, no QC or Rust descriptor calculation',process_peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
    print(json.dumps(dict(conformers=sum(r['states'] for r in rows),generation_wall_s=sum(r['conformer_generation_s'] for r in rows),placement_wall_s=sum(r['placement_and_coordinate_verification_s'] for r in rows))))

if __name__=='__main__':main()
