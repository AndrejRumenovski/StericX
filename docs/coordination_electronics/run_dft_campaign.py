"""Small prospective DFT refinement and vertical Ni spin/method sensitivity."""
import json
from common import ROOT,BASE,sha,write_json,run,utc
from pathlib import Path

def main():
    out=BASE/'dft_v1';out.mkdir(exist_ok=False)
    lu=json.loads((BASE/'lu_ingestion_v2/structures.json').read_text())
    jobs=[]
    for rep in ['free','PdL']:
        r=next(r for r in lu if r['identity']=='P(iPr)3' and r['representation']==rep)
        jobs.append(dict(name='PiPr3_'+rep,xyz=r['path'],identity='Lu2022:P(iPr)3:'+rep,xc='PBE',multiplicity=1,optimize=True,response=rep=='free',solvent='gas'))
    for xc in ['PBE','TPSSh']:
        for mult in [1,3]:jobs.append(dict(name=f'Ni_dppe_{xc}_{mult}',xyz=str((BASE/'crystals_v3/2012029.xyz').relative_to(ROOT)),identity='COD:2012029:Ni(dppe)Cl2',xc=xc,multiplicity=mult,optimize=False,response=False,solvent='gas'))
    write_json(out/'prospective_jobs.json',dict(utc=utc(),jobs=jobs,rationale='smallest source phosphine, free and mono-Pd; deposited Ni bidentate square-planar structure; two functionals and explicit singlet/triplet at fixed crystal geometry',
        controller_sha256=sha(Path(__file__)),limits='Ni spin differences are vertical method sensitivity; no ground-state or thermodynamic solution claim'))
    results=[]
    for job in jobs:
        target=out/job['name'];command=['/tmp/stericx-coordination-qc/bin/python',str(ROOT/'docs/coordination_electronics/pyscf_export.py'),'--xyz',str(ROOT/job['xyz']),'--output',str(target),
            '--charge','0','--multiplicity',str(job['multiplicity']),'--identity',job['identity'],'--xc',job['xc'],'--dispersion','d3bj','--solvent',job['solvent'],'--threads','2']
        if job['optimize']:command.append('--optimize')
        if job['response']:command.append('--response')
        receipt=run(command,out/(job['name']+'_process'),timeout=1800,env={'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'2'})
        results.append(dict(job=job,receipt=receipt));print(json.dumps(dict(name=job['name'],returncode=receipt.get('returncode'),wall_s=receipt['wall_s'])),flush=True)
    write_json(out/'results.json',results)

if __name__=='__main__':main()
