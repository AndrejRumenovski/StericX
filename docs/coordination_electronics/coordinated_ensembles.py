"""Exploratory source-mapped PdL model ensembles; no response table is read."""
import json,concurrent.futures,copy
from pathlib import Path
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem
from common import BASE,ROOT,sha,write_json,run,utc
from ingest_lu import read_xyz
from extract_features import audit

def main():
    out=BASE/'coordinated_ensembles_v1';out.mkdir(exist_ok=False)
    structures=json.loads((BASE/'lu_ingestion_v2/structures.json').read_text());ligands={r['identity']:r for r in json.loads((BASE/'lu_ingestion_v2/ligands.json').read_text())}
    selected=sorted([r for r in structures if r['representation']=='PdL' and r['identity']!='P(sBu)3'],key=lambda r:r['identity'])
    write_json(out/'prospective_jobs.json',dict(utc=utc(),controller_sha256=sha(Path(__file__)),identities=[r['identity'] for r in selected],
        protocol_status='exploratory extension after primary single-state model results; parameters locked before generation; no response-based ligand/geometry selection',
        initial_geometries='three ETKDGv3 free phosphine conformers per identity; map to published atom order; Pd placed opposite donor substituent vector sum at that source Pd-P distance; no ancillary ligand inferred',
        spin='neutral Pd(0), d10 singlet hypothesis',origin='newly generated simplified monoligated model, not established catalyst',
        method='GFN2-xTB tight gas-phase optimization, 1 thread/job, 2 independent workers',seeds=[20261130+i for i in range(16)],
        deduplication='later merge same-species optimized heavy-atom Kabsch RMSD<0.1 A and |dE|<0.05 kcal/mol; no degeneracy inference',
        evaluation='same eligible observations and frozen family splits; first admitted/min-energy state vs unweighted mean and approximate electronic Boltzmann mean at 298.15 K; 7 features each; report incomplete ligand coverage',minimum_certificate=False))
    jobs=[];generation=[]
    for number,source in enumerate(selected):
        m=Chem.AddHs(Chem.MolFromSmiles(ligands[source['identity']]['smiles']));params=AllChem.ETKDGv3();params.randomSeed=20261130+number;params.numThreads=1;params.enforceChirality=True;params.pruneRmsThresh=-1.
        ids=list(AllChem.EmbedMultipleConfs(m,numConfs=3,params=params));generation.append(dict(identity=source['identity'],conformers=len(ids)))
        elements,original=read_xyz(ROOT/source['path']);mapping=source['mappings'][0];metal=source['definition']['metal_index'];donor=mapping['donor_indices'][0]
        distance=np.linalg.norm(original[metal]-original[donor]);refmap={int(i):j for i,j in mapping['reference_to_original'].items()}
        for ci in ids:
            job=out/f'{number:02d}_{ci}';job.mkdir();coords=original.copy();conf=m.GetConformer(ci)
            for i,j in refmap.items():coords[j]=conf.GetAtomPosition(i)
            vectors=coords[mapping['donor_neighbors']]-coords[donor];direction=-np.sum(vectors/np.linalg.norm(vectors,axis=1)[:,None],axis=0)
            if np.linalg.norm(direction)<1e-4:write_json(job/'generation_failure.json',dict(reason='ambiguous donor direction'));continue
            coords[metal]=coords[donor]+distance*direction/np.linalg.norm(direction)
            path=job/'input.xyz';path.write_text(f'{len(elements)}\nGenerated simplified neutral singlet PdL model; ETKDGv3 seed {20261130+number}; no active-species assertion\n'+''.join(f'{e} '+' '.join(f'{v:.12f}' for v in r)+'\n' for e,r in zip(elements,coords)))
            check=audit(source,path);write_json(job/'initial_audit.json',check)
            if not check['accepted']:continue
            jobs.append((source,job))
    write_json(out/'generation.json',generation)
    def calculate(pair):
        source,job=pair;receipt=run([str(ROOT/'.stericx/tools/xtb-6.4.0/bin/xtb'),'input.xyz','--gfn','2','--chrg','0','--uhf','0','--opt','tight','--json'],job/'process',timeout=600,cwd=job,
            env={'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'1'})
        stdout=(job/'process/stdout.txt').read_text();stderr=(job/'process/stderr.txt').read_text();converged=receipt.get('returncode')==0 and 'GEOMETRY OPTIMIZATION CONVERGED' in stdout and 'normal termination of xtb' in stderr
        check=audit(source,job/'xtbopt.xyz') if (job/'xtbopt.xyz').exists() else dict(accepted=False,reason='no final coordinates')
        result=dict(source=source,job=str(job.relative_to(ROOT)),scc_converged=converged,optimization_converged=converged,minimum_certified=False,audit=check,accepted=converged and check['accepted'],receipt=receipt)
        write_json(job/'record.json',result);print(json.dumps(dict(identity=source['identity'],job=job.name,accepted=result['accepted'],seconds=receipt['wall_s'])),flush=True);return result
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(calculate,jobs))
    write_json(out/'results.json',results)

if __name__=='__main__':main()
