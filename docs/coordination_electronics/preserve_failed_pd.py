"""Preserve the timed-out trajectory; run a distinct source-geometry single point."""
import json,re,shutil
from pathlib import Path
from common import ROOT,BASE,run,write_json,sha,utc

def main():
    out=BASE/'pd_source_sp_v1';out.mkdir(exist_ok=False)
    failed=BASE/'dft_v1/PiPr3_PdL_process';receipt=json.loads((failed/'receipt.json').read_text());assert 'timed out' in receipt.get('error','')
    log=(failed/'stderr.txt').read_text();prefix=Path(re.search(r'^input\s+(\S+)\s*$',log,re.M).group(1));trajectory=Path(str(prefix)+'_optim.xyz')
    saved=out/'failed_optimization_trajectory.xyz';shutil.copyfile(trajectory,saved)
    lines=saved.read_text().splitlines();n=int(lines[0]);assert len(lines)%(n+2)==0
    last=out/'failed_last_frame.xyz';last.write_text('\n'.join(lines[-(n+2):])+'\n')
    lu=json.loads((BASE/'lu_ingestion_v2/structures.json').read_text());r=next(r for r in lu if r['identity']=='P(iPr)3' and r['representation']=='PdL')
    write_json(out/'lock.json',dict(utc=utc(),failed_receipt=receipt,trajectory_source=str(trajectory),trajectory_sha256=sha(saved),frames=len(lines)//(n+2),last_frame_sha256=sha(last),
        admission='Failed trajectory is retained, not accepted as an optimized geometry. The separate single point uses the original published source coordinates.',source_xyz=r['path'],source_sha256=sha(ROOT/r['path']),timeout_s=600,controller_sha256=sha(Path(__file__))))
    print(run(['/tmp/stericx-coordination-qc/bin/python',str(ROOT/'docs/coordination_electronics/pyscf_export.py'),'--xyz',str(ROOT/r['path']),'--output',str(out/'calculation'),'--charge','0','--multiplicity','1','--identity','Lu2022:P(iPr)3:PdL','--xc','PBE','--dispersion','d3bj','--threads','2'],out/'process',timeout=600,env={'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'2'}))

if __name__=='__main__':main()
