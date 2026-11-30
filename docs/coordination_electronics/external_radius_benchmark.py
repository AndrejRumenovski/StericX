"""Fresh source-bound Morfeus/DBSTEP common-grid comparison; no default-grid claim."""
import argparse,difflib,json,os,statistics,sys,subprocess,shutil
from pathlib import Path
from common import ROOT,BASE,sha,write_json,utc
sys.path.insert(0,str(ROOT/'scripts'));import profile_stericx as harness
sys.path.insert(0,str(ROOT/'docs/ultimate_engine'))
from host_activity import measure,postflight
from benchmark_artifacts import compact_metrics

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=['preflight','timing'],required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--quiet-window-confirmed',action='store_true');p.add_argument('--diagnostic',action='store_true');a=p.parse_args()
    if a.phase=='timing' and not (a.quiet_window_confirmed or a.diagnostic):p.error('Quiet-window confirmation required for controlled timing')
    out=a.output.resolve();out.mkdir(exist_ok=False)
    shutil.copyfile(Path(__file__),out/'controller.py')
    gate=ROOT/'.stericx/occupancy_precision/competitive_radius_gate/summary.json';g=json.loads(gate.read_text());assert g['complete'] and g['passed'] and not g['failures']
    # The historical gate was run before its CLI path-parameter extension. Recover
    # its exact controller from Git; every other historical binding must match.
    historical_controller=out/'historical_radius_gate.py'
    historical_controller.write_bytes(subprocess.check_output(['git','show','69faf820:docs/occupancy_precision/radius_gate.py'],cwd=ROOT))
    for p,h in g['bindings'].items():
        witness=historical_controller if Path(p)==ROOT/'docs/occupancy_precision/radius_gate.py' else Path(p)
        assert sha(witness)==h,(p,h,sha(witness))
    old=ROOT/'.stericx/occupancy_precision/final_profile/source/src/geometry/buried_volume.rs';current=ROOT/'src/geometry/buried_volume.rs'
    changes=difflib.SequenceMatcher(None,old.read_text().splitlines(),current.read_text().splitlines(),autojunk=False).get_opcodes()
    assert all(tag in ['equal','insert'] for tag,*_ in changes),'Historical finite-grid implementation changed; repeat the independent point-decision admission gate'
    build=BASE/'external_radius_build_v2';br=json.loads((build/'receipt.json').read_text());lock=json.loads((build/'lock.json').read_text())
    assert all(sha(ROOT/p)==h for p,h in lock['production_sources'].items())
    binary=build/'radius_workflow';assert sha(binary)==br['binary_sha256']
    python=ROOT/'.stericx/paton/reference/venv/bin/python';worker=ROOT/'docs/occupancy_precision/radius_worker.py'
    environment=json.loads(subprocess.check_output([str(python),'-c',"import importlib,importlib.metadata as m,json,sys; print(json.dumps({'python':sys.version,'packages':{d.metadata['Name']:d.version for d in m.distributions()},'modules':{n:importlib.import_module(n).__file__ for n in ['morfeus.buried_volume','morfeus.geometry','dbstep.sterics']}}))"],text=True))
    dependencies=[ROOT/'docs/ultimate_engine/competitive_worker.py',ROOT/'docs/benchmarks/morfeus_current/revision_policy/admitted_campaign/morfeus_batch.py',*[Path(p) for p in environment['modules'].values()]]
    paths=[r['path'] for r in g['rows']];assert len(paths)==12
    record=dict(utc=utc(),phase=a.phase,scope='functional admission only' if a.phase=='preflight' else 'ordinary-load diagnostic' if a.diagnostic else 'user-confirmed controlled timing',
        scientific_scope=g['scope'],radii=g['radii'],historical_point_decisions=g['point_decisions'],finite_grid_source_edits='insertions only; no historical source lines deleted or replaced',
        bindings={str(p):sha(p) for p in [Path(__file__),gate,binary,worker,old,current,build/'receipt.json',build/'lock.json',*dependencies,*[Path(x) for x in paths]]},environment=environment,
        pairs=8,warmups_per_tool=1,tools=['native','morfeus','dbstep'],configs=[dict(count=12,threads=t,scope=s) for t in [1,6] for s in ['fresh_process','warm_workflow']],runs=[],complete=False)
    def save():(out/'journal.json').write_text(json.dumps(record,indent=2,allow_nan=False)+'\n')
    record['host_preflight']=measure(10.);save()
    if a.phase=='timing' and not a.diagnostic and not record['host_preflight']['quiet']:raise SystemExit('Host gate failed; preserve this attempt')
    launcher=harness.build_launcher(out/'launcher');env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1');env.pop('STERICX_PROFILE_PATH',None)
    for config in record['configs']:
        threads=config['threads'];warm=3 if config['scope']=='warm_workflow' else 0
        for pair in ([-1] if a.phase=='preflight' else range(-1,8)):
            for tool in (['native','morfeus','dbstep'] if pair%2==0 else ['dbstep','morfeus','native']):
                argv=[str(binary),str(warm),*paths] if tool=='native' else [str(python),str(worker),'--tool',tool,'--workers',str(threads),'--warm-iterations',str(warm),*paths]
                folder=out/f'{config["scope"]}_t{threads}_{pair}_{tool}';trial=dict(config=config,pair=pair,warmup=pair<0,tool=tool,argv=argv,status='started');record['runs'].append(trial);save()
                metrics=harness.measure(argv,dict(env,RAYON_NUM_THREADS=str(threads)),set([2] if threads==1 else range(6)),folder,launcher);trial['metrics']=compact_metrics(metrics,folder)
                assert metrics.get('exit_code',metrics.get('returncode',0))==0
                result=json.loads((folder/'stdout.txt').read_text());assert result['rows']==[r[tool] for r in g['rows']],(config,tool)
                trial.update(status='passed',scientific_values_exact_to_admitted_tool_reference=True,warm_elapsed_ns=result['warm_elapsed_ns']);save()
        print(config,flush=True)
    assert all(sha(Path(p))==h for p,h in record['bindings'].items())
    record['host_postflight']=postflight(out);record['quiet_endpoints']=record['host_preflight']['quiet'] and record['host_postflight']['quiet'];record['complete']=True;record['summary']=[]
    if a.phase=='timing':
        for config in record['configs']:
            stats={}
            for tool in record['tools']:
                rr=[r for r in record['runs'] if r['config']==config and r['tool']==tool and not r['warmup']]
                seconds=[r['metrics']['wall_ns']/1e9 if config['scope']=='fresh_process' else statistics.median(r['warm_elapsed_ns'])/1e9 for r in rr]
                median=statistics.median(seconds);stats[tool]=dict(seconds=seconds,median_s=median,mad_s=statistics.median(abs(x-median) for x in seconds),profiles_per_second=12/median,
                    median_process_cpu_s=statistics.median(r['metrics']['cpu_user_s']+r['metrics']['cpu_system_s'] for r in rr),median_process_peak_rss_bytes=statistics.median(r['metrics']['peak_rss_bytes'] for r in rr))
            record['summary'].append(dict(config=config,stats=stats,morfeus_over_native=stats['morfeus']['median_s']/stats['native']['median_s'],dbstep_kernel_workflow_over_native=stats['dbstep']['median_s']/stats['native']['median_s']))
    save();print(json.dumps(dict(complete=True,scope=record['scope'],runs=len(record['runs']),quiet_endpoints=record['quiet_endpoints'])))

if __name__=='__main__':main()
