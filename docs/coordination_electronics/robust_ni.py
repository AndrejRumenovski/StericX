"""Bounded CIAH numerical-solver sensitivity after observed Ni DIIS oscillation."""
import argparse,hashlib
from pathlib import Path
from common import ROOT,BASE,run,write_json,sha,utc

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--xc',choices=['PBE','TPSSh'],required=True);p.add_argument('--multiplicity',type=int,choices=[1,3],required=True);a=p.parse_args()
    out=a.output.resolve();out.mkdir(exist_ok=False);original=ROOT/'docs/coordination_electronics/pyscf_export.py';source=original.read_text();(out/'original_adapter.py').write_text(source)
    assert source.count('        return mf\n')==1
    source=source.replace('        return mf\n','        mf = mf.newton()\n        mf.max_cycle = 40\n        return mf\n')
    source=source.replace('a=p.parse_args();a.output.mkdir','a=p.parse_args();a.scf_solver="CIAH second-order; max_cycle40; unchanged energy/grid thresholds";a.output.mkdir')
    adapter=out/'adapter.py';adapter.write_text(source);xyz=BASE/'crystals_v3/2012029.xyz'
    write_json(out/'lock.json',dict(utc=utc(),source_xyz_sha256=sha(xyz),original_adapter_sha256=sha(original),modified_adapter_sha256=sha(adapter),controller_sha256=sha(Path(__file__)),xc=a.xc,multiplicity=a.multiplicity,timeout_s=600,
        reason='Default Ni SCF shows large nonmonotonic energy/gradient oscillations. Test documented CIAH solver with identical chemical model and convergence threshold; no model-prediction inputs change.',reference='https://pyscf.org/user/scf.html#converging-scf-iterations'))
    print(run(['/tmp/stericx-coordination-qc/bin/python',str(adapter),'--xyz',str(xyz),'--output',str(out/'calculation'),'--charge','0','--multiplicity',str(a.multiplicity),'--identity','COD:2012029:Ni(dppe)Cl2','--xc',a.xc,'--dispersion','d3bj','--threads','2'],out/'process',timeout=600,env={'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'2','PYTHONPATH':str(ROOT/'docs/coordination_electronics')}))

if __name__=='__main__':main()
