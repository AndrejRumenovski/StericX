"""Audit reported replicate arithmetic and blanks without changing source outcomes."""
import json
import numpy as np
from common import BASE,write_json


def main():
    rows=json.loads((BASE/'ingestion_v2/observations.json').read_text());quality=[]
    for r in rows:
        if 'replicates' not in r:continue
        x=np.array(r['replicates']);mean=float(x.mean());sd=float(x.std(ddof=1));delta=r['value']-mean
        quality.append(dict(observation_id=r['observation_id'],source_id=r['source_ligand_id'],
            published_mean=r['value'],replicate_arithmetic_mean=mean,sample_sd=sd,standard_error=sd/len(x)**.5,
            published_minus_arithmetic=delta,within_joint_rounding=abs(delta)<=.001,
            disposition='Use published mean in author-response lane; preserve arithmetic discrepancy, never silently repair'))
    write_json(BASE/'data_quality_v1.json',dict(heck_replicates=quality,zero_phoss_yields=sum(r['dataset'].startswith('PHOSS') and r['value']==0 for r in rows),
        missing_rows=[r['observation_id'] for r in rows if r['value'] is None],
        unreported_uncertainty='No numeric assay error or detection limit assigned when the source supplies none',
        suzuki_source_discrepancy='Table S7 and author modeling Table S11 contain differing values, including ligand 5 (2.242 versus 1.94). These remain separate source evidence.'),exclusive=True)


if __name__=='__main__':main()
