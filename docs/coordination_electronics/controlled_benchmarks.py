"""Fixed paired workloads, source seals, host gates and complete trial retention."""
import argparse,json,os,sys,statistics
from pathlib import Path
from common import ROOT,BASE,write_json,sha,utc
sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'docs/ultimate_engine'))
import profile_stericx as harness
from host_activity import measure,postflight
from benchmark_artifacts import compact_metrics,retain_fingerprint

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--preflight-only',action='store_true');p.add_argument('--diagnostic',action='store_true');p.add_argument('--quiet-window-confirmed',action='store_true');a=p.parse_args()
    if not (a.preflight_only or a.diagnostic or a.quiet_window_confirmed):p.error('controlled timing requires the requested quiet-window confirmation')
    out=a.output.resolve();out.mkdir(exist_ok=False);manifest_path=ROOT/'.stericx/profiling/scientifically_validated_optimization/corrected_workloads_v2/workloads/manifest.json';manifest=json.loads(manifest_path.read_text());harness.verify_manifest(manifest)
    cli={'baseline':BASE/'performance_build/baseline_stericx','final':BASE/'performance_build/final_stericx'}
    new={'baseline':BASE/'parser_control_build_v2/benchmark','final':BASE/'performance_build/final_combined'}
    paths=[manifest_path,Path(__file__),*cli.values(),*new.values(),BASE/'profiling_baseline/free.json',BASE/'profiling_baseline/metal.json']
    journal=dict(utc=utc(),scope='functional preflight only' if a.preflight_only else 'ordinary-load diagnostic' if a.diagnostic else 'user-confirmed controlled timing with measured quiet endpoints',pairs=8,warmups_per_side=1,bindings={str(p):sha(p) for p in paths},attempts=[],complete=False)
    def save():(out/'journal.json').write_text(json.dumps(journal,indent=2,allow_nan=False)+'\n')
    journal['host_preflight']=measure(10.);save()
    if not (a.preflight_only or a.diagnostic) and not journal['host_preflight']['quiet']:raise SystemExit('Host gate failed; no timing performed. Preserve this attempt.')
    launcher=harness.build_launcher(out/'launcher');env=dict(os.environ,LC_ALL='C',RAYON_NUM_THREADS='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1');env.pop('STERICX_PROFILE_PATH',None)
    tasks=[]
    for threads in [1,2,4,6]:
        for name in ['conformers_56','descriptors_10000']:tasks.append(dict(kind='legacy',name=name,threads=threads,calculations=manifest['workloads'][name]['expected_records']))
    for molecule in ['free','metal']:
        for mode,count in [('xyz',20000),('electronic',5000),('geometry',500),('combined',500),('certified',20),('aggregation',500)]:tasks.append(dict(kind='integrated',name=molecule+'_'+mode,molecule=molecule,mode=mode,count=count,threads=1))
        for threads in [1,2,4,6]:tasks.append(dict(kind='integrated',name=molecule+'_batch',molecule=molecule,mode='batch',count=50,threads=threads))
    journal['tasks']=tasks;save();expected={}
    for task in tasks:
        t=task['threads'];affinity=[2] if t==1 else [2,3] if t==2 else list(range(t))
        for pair in ([-1] if a.preflight_only else range(-1,8)):
            for side in (['baseline','final'] if pair<0 or pair%2==0 else ['final','baseline']):
                folder=out/task['kind']/f'{task["name"]}_t{t}'/f'{pair}_{side}'
                if task['kind']=='legacy':
                    work=manifest['workloads'][task['name']];argv=[str(cli[side]),*work['argv']]
                else:argv=[str(new[side]),task['mode'],str(BASE/f'profiling_baseline/{task["molecule"]}.json'),str(task['count']),str(t)]
                trial=dict(task=task,pair=pair,side=side,warmup=pair<0,affinity=affinity,status='started');journal['attempts'].append(trial);save()
                m=harness.measure(argv,dict(env,RAYON_NUM_THREADS=str(t)),set(affinity),folder,launcher);trial['metrics']=compact_metrics(m,folder);assert m.get('exit_code',m.get('returncode',0))==0
                if task['kind']=='legacy':
                    scientific=harness.check_result(work,folder);assert scientific==expected.setdefault(task['name'],scientific)
                    trial['scientific']=retain_fingerprint(scientific,out/'fingerprints'/(task['name']+'.json'))
                else:trial['inner_timing']=json.loads((folder/'stdout.txt').read_text())
                trial['status']='passed';save()
        print(task['kind'],task['name'],t,flush=True)
    harness.verify_manifest(manifest)
    assert all(sha(Path(p))==h for p,h in journal['bindings'].items())
    journal['host_postflight']=postflight(out);journal['quiet_endpoints']=journal['host_preflight']['quiet'] and journal['host_postflight']['quiet'];journal['complete']=True
    summary=[]
    if not a.preflight_only:
        for task in tasks:
            trials=[r for r in journal['attempts'] if r['task']==task and not r['warmup']];stats={}
            for side in ['baseline','final']:
                rr=[r for r in trials if r['side']==side];v=[r['metrics']['wall_ns']/1e9 if task['kind']=='legacy' else r['inner_timing']['seconds'] for r in rr]
                stats[side]=dict(seconds=v,median_s=statistics.median(v),mad_s=statistics.median(abs(x-statistics.median(v)) for x in v),min_s=min(v),max_s=max(v))
            count=task.get('calculations',task.get('count',1)*(32 if task.get('mode')=='batch' else 1))
            summary.append(dict(task=task,stats=stats,baseline_over_final=stats['baseline']['median_s']/stats['final']['median_s'],final_calculations_per_second=count/stats['final']['median_s']))
    journal['summary']=summary;save()
    print(json.dumps(dict(complete=True,quiet_endpoints=journal['quiet_endpoints'],scope=journal['scope'],trials=len(journal['attempts']))))

if __name__=='__main__':main()
