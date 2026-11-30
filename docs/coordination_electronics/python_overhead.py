"""Warmed public Python API timing, with all transport costs included."""
import argparse,json,time,statistics
from pathlib import Path
import stericx
from common import BASE,write_json,sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False);rows=[]
    for molecule in ['free','metal']:
        request=json.loads((BASE/f'profiling_baseline/{molecule}.json').read_text());request['certified']=None;request['profile_radii']=[]
        expected=stericx.molecular_features([request],threads=1)[0];assert 'Ok' in expected
        for batch_size in [1,32]:
            for threads in ([1] if batch_size==1 else [1,2,4,6]):
                requests=[request]*batch_size;assert stericx.molecular_features(requests,threads=threads)==[expected]*batch_size
                iterations=200 if batch_size==1 else 20
                for repeat in range(5):
                    start=time.perf_counter();cpu=time.process_time()
                    for _ in range(iterations):result=stericx.molecular_features(requests,threads=threads)
                    wall=time.perf_counter()-start;cpu=time.process_time()-cpu;assert result==[expected]*batch_size
                    rows.append(dict(molecule=molecule,batch_size=batch_size,threads=threads,iterations=iterations,repeat=repeat,seconds=wall,process_cpu_s=cpu,calculations_per_second=iterations*batch_size/wall))
    write_json(out/'measurements.json',rows);write_json(out/'receipt.json',dict(controller_sha256=sha(Path(__file__)),binding_sha256=sha(Path(stericx._native.__file__)),scope='public Python dictionary/JSON transport + Rust validation/extraction + returned Python objects; no quantum solver; no quiet-window assertion without host receipt'))
    print(json.dumps(dict(measurements=len(rows))))

if __name__=='__main__':main()
