"""One isolated numerical response-refinement experiment; retain original tensor."""
from common import ROOT,BASE,DOC,write_json,run,sha,utc

def main():
    out=BASE/'response_refinement_v1';out.mkdir(exist_ok=False)
    original=DOC/'pyscf_export.py';source=original.read_text()
    needle='mf.xc=a.xc;mf.grids.level=3;mf.conv_tol=1e-9;mf.max_cycle=100'
    assert source.count(needle)==1
    adapter=out/'adapter.py';adapter.write_text(source.replace(needle,'mf.xc=a.xc;mf.grids.level=4;mf.conv_tol=1e-12;mf.conv_tol_grad=1e-8;mf.max_cycle=150'))
    write_json(out/'lock.json',dict(utc=utc(),reason='Original PiPr3 finite-field tensor asymmetry ~0.123 au fails existing static-tensor validation; do not symmetrize or relax acceptance',
        original_adapter_sha256=sha(original),refined_adapter_sha256=sha(adapter),changes='SCF E tolerance1e-12, gradient1e-8; gridlevel4; maxcycles150; same field1e-4; fixed converged geometry; one refinement attempt'))
    argv=['/tmp/stericx-coordination-qc/bin/python',str(adapter),'--xyz',str(BASE/'dft_v1/PiPr3_free/optimized.xyz'),'--output',str(out/'calculation'),'--charge','0','--multiplicity','1','--identity','Lu2022:P(iPr)3:free','--xc','PBE','--dispersion','d3bj','--response','--threads','2']
    print(run(argv,out/'process',timeout=900,env={'PYTHONPATH':str(DOC),'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'2'}))

if __name__=='__main__':main()
