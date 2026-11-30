"""Reschedule only owned queued Ni jobs; preserve interrupted attempts and receipts."""
import argparse,concurrent.futures,json,os,resource,signal,time
from pathlib import Path
from common import ROOT,BASE,run,write_json,sha,utc

def main():
    p=argparse.ArgumentParser();p.add_argument('--original-controller-pid',type=int,required=True);a=p.parse_args()
    parent=Path(f'/proc/{a.original_controller_pid}')
    assert b'run_dft_campaign.py' in (parent/'cmdline').read_bytes()
    out=BASE/'ni_parallel_v1';out.mkdir(exist_ok=False)
    original=BASE/'dft_v1';jobs=[j for j in json.loads((original/'prospective_jobs.json').read_text())['jobs'] if j['name'].startswith('Ni_') and j['name']!='Ni_dppe_PBE_1']
    targets={str(original/j['name']) for j in jobs}
    write_json(out/'lock.json',dict(utc=utc(),jobs=jobs,workers=3,threads_per_job=2,blas_threads=1,timeout_per_job_s=1800,
        reason='First Ni SCF demonstrates a major wall-time bottleneck. Run the three remaining independent fixed-geometry jobs concurrently on six physical cores, with unchanged scientific settings. Preserve original interrupted queue attempts; do not label administrative cancellations SCF failures.',
        original_controller_pid=a.original_controller_pid,controller_sha256=sha(Path(__file__)),adapter_sha256=sha(ROOT/'docs/coordination_electronics/pyscf_export.py')))
    while not (original/'Ni_dppe_PBE_1_process/receipt.json').exists():time.sleep(.5)
    interrupted=[];seen=set()
    while not (original/'results.json').exists():
        children=parent/f'task/{a.original_controller_pid}/children'
        if not children.exists():raise RuntimeError('Original controller disappeared before preserving its results')
        for token in children.read_text().split():
            pid=int(token)
            if pid in seen:continue
            proc=Path(f'/proc/{pid}')
            try:argv=[x.decode() for x in (proc/'cmdline').read_bytes().split(b'\0') if x]
            except FileNotFoundError:continue
            if '--output' not in argv:continue
            target=argv[argv.index('--output')+1]
            if target not in targets or str(ROOT/'docs/coordination_electronics/pyscf_export.py') not in argv:continue
            # Direct-child membership and exact target/adapter checks constrain
            # signals to this campaign's newly started queued calculations.
            seen.add(pid);interrupted.append(dict(pid=pid,argv=argv,utc=utc(),reason='administratively rescheduled with identical settings'))
            os.kill(pid,signal.SIGTERM)
        time.sleep(.05)
    write_json(out/'administrative_reschedules.json',interrupted)
    while not (BASE/'ni_ciah_PBE_1_v1/process/receipt.json').exists():time.sleep(.5)
    # Original controller and CIAH pilot are now finished: at most six QC threads.
    start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
    def calculate(job):
        target=out/job['name'];cmd=['/tmp/stericx-coordination-qc/bin/python',str(ROOT/'docs/coordination_electronics/pyscf_export.py'),'--xyz',str(ROOT/job['xyz']),'--output',str(target),'--charge','0','--multiplicity',str(job['multiplicity']),'--identity',job['identity'],'--xc',job['xc'],'--dispersion','d3bj','--solvent','gas','--threads','2']
        r=run(cmd,out/(job['name']+'_process'),timeout=1800,env={'OMP_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1','MKL_NUM_THREADS':'2'});print(json.dumps(dict(job=job['name'],receipt=r)),flush=True);return dict(job=job,receipt=r)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(calculate,jobs))
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    write_json(out/'results.json',results);write_json(out/'receipt.json',dict(elapsed_calculation_wall_s=time.monotonic()-start,aggregate_child_cpu_s=(after.ru_utime+after.ru_stime)-(before.ru_utime+before.ru_stime),cumulative_children_maxrss_kib=after.ru_maxrss,per_job_cpu_warning='Concurrent common.run child CPU deltas overlap; only this controller-wide aggregate is exclusive',completed=len(results)))

if __name__=='__main__':main()
