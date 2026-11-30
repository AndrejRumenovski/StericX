"""Small ALPB-THF sensitivity, explicitly distinct from experimental amine solvent."""
import json,copy
from pathlib import Path
import stericx
from common import ROOT,BASE,write_json,run,sha,utc
from extract_features import request,audit

def main():
    out=BASE/'solvent_sensitivity_v1';out.mkdir(exist_ok=False)
    rows=[r for r in json.loads((BASE/'lu_ingestion_v2/structures.json').read_text()) if r['identity']=='P(iPr)3']
    write_json(out/'lock.json',dict(utc=utc(),structures=[r['path'] for r in rows],method='GFN2-xTB tight optimization ALPB THF; charge0 multiplicity1',
        purpose='environment sensitivity only; THF is not the experimental diisopropylamine solvent; no solution free energies',controller_sha256=sha(Path(__file__))))
    results=[];requests=[]
    for r in rows:
        job=out/r['representation'];job.mkdir();(job/'input.xyz').write_bytes((ROOT/r['path']).read_bytes())
        receipt=run([str(ROOT/'.stericx/tools/xtb-6.4.0/bin/xtb'),'input.xyz','--gfn','2','--chrg','0','--uhf','0','--opt','tight','--alpb','thf','--json'],job/'process',timeout=600,cwd=job,env={'OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'})
        path=job/'xtbopt.xyz';stdout=(job/'process/stdout.txt').read_text();stderr=(job/'process/stderr.txt').read_text();check=audit(r,path) if path.exists() else dict(accepted=False)
        converged=receipt.get('returncode')==0 and 'GEOMETRY OPTIMIZATION CONVERGED' in stdout and 'normal termination of xtb' in stderr
        results.append(dict(representation=r['representation'],receipt=receipt,audit=check,converged=converged))
        if not converged or not check['accepted']:continue
        raw=json.loads((job/'xtbout.json').read_text());provenance=dict(program='xTB',version=raw['xtb version'],method='GFN2-xTB',basis='GFN2 element-specific minimal valence basis',ecp='GFN2 effective core/valence Hamiltonian',dispersion='self-consistent D4 in GFN2',solvent='ALPB THF',formal_charge=0,multiplicity=1,molecular_identity='',geometry_sha256=sha(path),source=str(job.relative_to(ROOT)))
        electronic=dict(kind='xtb640',json=(job/'xtbout.json').read_text(),stdout=stdout,stderr=stderr,exit_code=receipt['returncode'],wbo=(job/'wbo').read_text(),provenance=provenance,atomic_numbers=r['atomic_numbers'],atom_labels=r['atom_labels'])
        r=copy.deepcopy(r);r['method_as_printed']='new ALPB THF GFN2 tight model';
        if r['definition']:r['definition']['origin']='generated_model';r['definition']['provenance']='new ALPB THF GFN2 tight model from Lu source'
        requests.append(request(r,path,electronic))
    write_json(out/'optimization_audits.json',results);write_json(out/'requests.json',requests);features=stericx.molecular_features(requests,threads=1);write_json(out/'features.json',features)
    print(json.dumps(dict(converged=sum(r['converged'] for r in results),admitted=sum('Ok' in r for r in features))))

if __name__=='__main__':main()
