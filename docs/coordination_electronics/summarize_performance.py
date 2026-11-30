"""Paired descriptive timing and resource summaries; retain every trial."""
import argparse,json,random,statistics
from pathlib import Path
from common import write_json,sha

def quantile(values,p):
    values=sorted(values);x=(len(values)-1)*p;i=int(x)
    return values[i] if i==len(values)-1 else values[i]+(x-i)*(values[i+1]-values[i])

def main():
    p=argparse.ArgumentParser();p.add_argument('--benchmark',type=Path,required=True);a=p.parse_args()
    source=a.benchmark/'journal.json';journal=json.loads(source.read_text());assert journal['complete'] and journal['summary']
    rng=random.Random(20261130);rows=[]
    for summary in journal['summary']:
        task=summary['task'];trials=[r for r in journal['attempts'] if r['task']==task and not r['warmup']]
        sides={s:sorted((r for r in trials if r['side']==s),key=lambda r:r['pair']) for s in ['baseline','final']}
        assert [r['pair'] for r in sides['baseline']]==[r['pair'] for r in sides['final']]==list(range(8))
        def seconds(r):return r['metrics']['wall_ns']/1e9 if task['kind']=='legacy' else r['inner_timing']['seconds']
        b=[seconds(r) for r in sides['baseline']];f=[seconds(r) for r in sides['final']];ratios=[]
        for _ in range(10000):
            i=[rng.randrange(8) for _ in range(8)]
            ratios.append(statistics.median(b[j] for j in i)/statistics.median(f[j] for j in i))
        resources={}
        for side,rr in sides.items():
            resources[side]={
                'median_process_wall_s':statistics.median(r['metrics']['wall_ns']/1e9 for r in rr),
                'median_process_cpu_s':statistics.median(r['metrics']['cpu_user_s']+r['metrics']['cpu_system_s'] for r in rr),
                'median_process_peak_rss_bytes':statistics.median(r['metrics']['peak_rss_bytes'] for r in rr),
                'max_process_peak_rss_bytes':max(r['metrics']['peak_rss_bytes'] for r in rr),
            }
        rows.append({**summary,'paired_bootstrap95_ratio':[quantile(ratios,.025),quantile(ratios,.975)],'process_resources':resources})
    write_json(a.benchmark/'analysis.json',dict(scope=journal['scope'],quiet_endpoints=journal['quiet_endpoints'],rows=rows,
        inference_limit='Eight alternating pairs; fixed-workload paired bootstrap is descriptive, not a guarantee against temporal drift or independent campaign-level uncertainty. No outliers removed. Native inner timing excludes startup/transport; process resources include them.',
        seed=20261130,resamples=10000,journal_sha256=sha(source),controller_sha256=sha(Path(__file__))))
    for r in rows:print(r['task']['name'],r['task']['threads'],round(r['final_calculations_per_second'],2),round(r['baseline_over_final'],4),r['paired_bootstrap95_ratio'])

if __name__=='__main__':main()
