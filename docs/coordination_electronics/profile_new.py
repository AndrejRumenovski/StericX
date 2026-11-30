"""Source-bound diagnostic timings, allocation counts and optional Callgrind."""
import argparse,json,os
from pathlib import Path
from common import ROOT,BASE,run,sha,write_json,utc

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--binary',type=Path,required=True);p.add_argument('--alloc',type=Path,required=True);p.add_argument('--valgrind',action='store_true');p.add_argument('--instrument-only',action='store_true');a=p.parse_args()
    out=a.output.resolve();out.mkdir(exist_ok=False);a.binary=a.binary.resolve();a.alloc=a.alloc.resolve();inputs=BASE/'profiling_baseline'
    write_json(out/'prefit.json',dict(utc=utc(),binary_sha256=sha(a.binary),allocation_binary_sha256=sha(a.alloc),controller_sha256=sha(Path(__file__)),
        scope='ordinary-load diagnostic; quantum job may be active; not controlled speedup evidence',affinity=sorted(os.sched_getaffinity(0)),cpu_count=os.cpu_count()))
    results=[]
    for molecule in ([] if a.instrument_only else ['free','metal']):
        path=inputs/(molecule+'.json')
        for mode,count in [('xyz',10000),('electronic',2000),('geometry',200),('combined',200),('certified',10),('aggregation',200)]:
            for rep in range(3):
                folder=out/f'{molecule}_{mode}_{rep}';r=run(['/usr/bin/time','-v','-o',str(folder/'resources.txt'),str(a.binary),mode,str(path),str(count),'1'],folder,timeout=120)
                result=json.loads((folder/'stdout.txt').read_text()) if r.get('returncode')==0 else None;results.append(dict(molecule=molecule,mode=mode,rep=rep,receipt=r,result=result))
            folder=out/f'{molecule}_{mode}_alloc';r=run([str(a.alloc),mode,str(path),'3','1'],folder,timeout=120)
            results.append(dict(molecule=molecule,mode=mode,rep='allocation',receipt=r,result=json.loads((folder/'stdout.txt').read_text()) if r.get('returncode')==0 else None))
        for threads in [1,2,4,6]:
            folder=out/f'{molecule}_batch_t{threads}';r=run([str(a.binary),'batch',str(path),'20',str(threads)],folder,timeout=120)
            results.append(dict(molecule=molecule,mode='batch',threads=threads,receipt=r,result=json.loads((folder/'stdout.txt').read_text()) if r.get('returncode')==0 else None))
    write_json(out/'measurements.json',results)
    if a.valgrind:
        # LD_PRELOAD splits on spaces even when an environment value is quoted.
        # A verified no-space symlink lets Valgrind load its required interceptors.
        prefix=Path('/tmp/stericx-coordination-valgrind');target=BASE/'tools/valgrind'
        if not prefix.exists():prefix.symlink_to(target)
        assert prefix.resolve()==target.resolve()
        binary=prefix/'usr/bin/valgrind.bin';env={'VALGRIND_LIB':str(prefix/'usr/libexec/valgrind')};reports=[]
        for mode in ['electronic','combined']:
            folder=out/('callgrind_'+mode);r=run([str(binary),'--tool=callgrind','--separate-callers=40',f'--callgrind-out-file={folder}/callgrind.out',str(a.binary),mode,str(inputs/'metal.json'),'100','1'],folder,timeout=300,env=env)
            reports.append(r)
            if r.get('returncode')==0:reports.append(run(['/tmp/stericx-coordination-qc/bin/python',str(ROOT/'docs/ultimate_engine/callgrind_flamegraph.py'),str(folder/'callgrind.out'),str(folder/'flamegraph.svg')],out/('flamegraph_'+mode)))
        folder=out/'memcheck';reports.append(run([str(binary),'--tool=memcheck','--error-exitcode=99','--leak-check=full','--errors-for-leak-kinds=definite',str(a.binary),'combined',str(inputs/'metal.json'),'5','1'],folder,timeout=300,env=env))
        write_json(out/'instrumentation.json',reports)
    print(json.dumps(dict(output=str(out),measurements=len(results),failures=sum(r['receipt'].get('returncode')!=0 for r in results))))

if __name__=='__main__':main()
