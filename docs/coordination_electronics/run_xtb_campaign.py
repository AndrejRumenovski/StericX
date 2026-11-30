"""Prospectively fixed, serial GFN2 workflow; raw files and failures retained."""
import argparse
import json
import shutil
from pathlib import Path
from common import BASE,ROOT,sha,write_json,run,utc

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
    p.add_argument('--mode',choices=['single','optimize'],required=True);a=p.parse_args()
    a.output=a.output.resolve();a.output.mkdir(exist_ok=False);rows=json.loads((BASE/'lu_ingestion_v2/structures.json').read_text())
    if a.mode=='optimize':rows=[r for r in rows if r['identity'] in ['P(iPr)3','P(nBu)3','PCy3']]
    jobs=[dict(identity=r['identity'],representation=r['representation'],source_sha256=r['sha256']) for r in rows]
    write_json(a.output/'prospective_jobs.json',dict(utc=utc(),controller_sha256=sha(Path(__file__)),jobs=jobs,
        rationale='smallest branched acyclic, flexible linear acyclic, cyclohexyl class; all three source stoichiometries; no rate values read',
        method='GFN2-xTB 6.4.0; explicit neutral singlets; gas phase; preliminary method sensitivity, not spin-state adjudication'))
    xtb=ROOT/'.stericx/tools/xtb-6.4.0/bin/xtb';results=[]
    for n,r in enumerate(rows):
        job=a.output/f'{n:03d}_{r["representation"]}';job.mkdir()
        shutil.copyfile(ROOT/r['path'],job/'input.xyz')
        command=[str(xtb),'input.xyz','--gfn','2','--chrg','0','--uhf','0','--json']
        if a.mode=='optimize':command+=['--opt','tight']
        receipt=run(command,job/'process',timeout=600,env={'OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'},cwd=job)
        stdout=(job/'process/stdout.txt').read_text();stderr=(job/'process/stderr.txt').read_text()
        scc=receipt.get('returncode')==0 and 'convergence criteria satisfied' in stdout and 'normal termination of xtb' in stderr
        opt=None if a.mode=='single' else 'GEOMETRY OPTIMIZATION CONVERGED' in stdout
        result=dict(source=r,job=str(job.relative_to(ROOT)),scc_converged=scc,optimization_converged=opt,
            minimum_certified=False,solution_free_energy=False,receipt=receipt,
            files={f.name:sha(f) for f in job.iterdir() if f.is_file()})
        write_json(job/'record.json',result);results.append(result)
        print(json.dumps(dict(n=n,identity=r['identity'],representation=r['representation'],scc=scc,opt=opt,wall_s=receipt['wall_s'])),flush=True)
    write_json(a.output/'results.json',results)

if __name__=='__main__':main()
