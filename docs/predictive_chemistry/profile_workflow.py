"""Ordinary-load pipeline costs and matched allocation/scaling diagnostics."""
import json
from pathlib import Path
from common import BASE,ROOT,write_json,run_logged,sha


def scientific(value):
    if isinstance(value,dict):return {k:scientific(v) for k,v in value.items() if k not in {'elapsed_seconds','preparation_seconds'}}
    if isinstance(value,list):return [scientific(v) for v in value]
    return value


def read_rows(path):
    return sorted([json.loads(l) for l in path.read_text().splitlines()],key=lambda r:r['id'])


def main():
    out=BASE/'profiling_v1';out.mkdir(exist_ok=False)
    source=json.loads((BASE/'generated_new_v2/requests.json').read_text())[:3]
    subset=[{**q,'files':q['files'][:2]} for q in source];records=[]
    for certified in [False,True]:
        # Repeated finite-grid workload makes process launch less dominant.
        requests=[{**q,'id':q['id']+f'_rep{j}','certified':certified} for j in range(1 if certified else 20) for q in subset]
        request=out/('certified.json' if certified else 'grid.json');write_json(request,requests,exclusive=True)
        for instrumented,threads in [(False,1),(True,1),(True,3)]:
            name=f'{"certified" if certified else "grid"}_{"alloc" if instrumented else "plain"}_t{threads}'
            binary=Path('/tmp/stericx-predictive-profile/release/stericx-predictive-observer') if instrumented else ROOT/'docs/predictive_chemistry/observer/target/release/stericx-predictive-observer'
            run=run_logged([binary,request],out/name,timeout=900,env={'RAYON_NUM_THREADS':str(threads)})
            rows=read_rows(out/name/'stdout.txt');assert len(rows)==len(requests) and all('error'not in r for r in rows)
            if not instrumented:reference=scientific(rows)
            else:assert scientific(rows)==reference
            profile=None
            for line in (out/name/'stderr.txt').read_text().splitlines():
                if line.startswith('{'):profile=json.loads(line).get('profile')
            n=sum(len(q['files']) for q in requests)
            record=dict(name=name,instrumented=instrumented,threads=threads,n_conformers=n,run=run,
                binary_sha256=sha(binary),allocations=profile,conformers_per_wall_second=n/run['wall_s'],
                numerical_outputs_equal=True);records.append(record);print(name,run['wall_s'],flush=True)
    write_json(out/'summary.json',dict(records=records,scope='Ordinary shared-workstation load, including parsing/serialization; not a controlled speedup benchmark',
        allocation_caution='Atomic allocation instrumentation can alter timing; plain-versus-instrumented runs are diagnostic and not a performance claim',
        parallel_caution='Nonisolated single samples; background work and scheduling prevent reliable scaling claims'),exclusive=True)


if __name__=='__main__':main()
