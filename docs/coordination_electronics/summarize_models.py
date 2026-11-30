"""Prespecified paired family resampling and transparent domain coverage reports."""
import json
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.stats import spearmanr
from common import BASE,write_json,sha

def main():
    root=BASE/'models_v1';rows=json.loads((root/'primary_family_ridge_predictions.json').read_text());panels=defaultdict(dict)
    for r in rows:panels[r['panel']][r['observation_id']]=r
    pairs=[];rng=np.random.default_rng(20261130)
    for baseline,candidate in [('B_free','C_PdL'),('B_free','C_PdL2'),('B_free','E_free'),('C_PdL','F_PdL'),('C_PdL2','F_PdL2'),('B_free','F_PdL'),('B_free','F_PdL2'),('B3_free','D_free'),('D_free','E_free')]:
        keys=sorted(panels[baseline]);assert keys==sorted(panels[candidate]);groups=sorted({r['family'] for r in panels[baseline].values()})
        n=[];be=[];ce=[];bae=[];cae=[]
        for g in groups:
            b=[panels[baseline][i]['residual'] for i in keys if panels[baseline][i]['family']==g];c=[panels[candidate][i]['residual'] for i in keys if panels[candidate][i]['family']==g]
            n.append(len(b));be.append(np.sum(np.square(b)));ce.append(np.sum(np.square(c)));bae.append(np.sum(np.abs(b)));cae.append(np.sum(np.abs(c)))
        counts=rng.multinomial(len(groups),np.ones(len(groups))/len(groups),size=10000);den=counts@np.array(n)
        delta=np.sqrt((counts@np.array(ce))/den)-np.sqrt((counts@np.array(be))/den);dm=(counts@(np.array(cae)-bae))/den
        pairs.append(dict(baseline=baseline,candidate=candidate,delta_rmse=float(np.sqrt(sum(ce)/sum(n))-np.sqrt(sum(be)/sum(n))),delta_mae=float((sum(cae)-sum(bae))/sum(n)),
            family_bootstrap95_delta_rmse=np.quantile(delta,[.025,.975]).tolist(),family_bootstrap95_delta_mae=np.quantile(dm,[.025,.975]).tolist(),n_families=len(groups),seed=20261130,draws=10000,
            interpretation='fixed cross-fitted predictions; only three ligand subclasses; no refit, multiplicity adjustment, or causal claim'))
    domains=[]
    for name,panel in panels.items():
        rr=list(panel.values())
        if rr[0]['domain'] is None:continue
        errors=np.array([abs(r['residual']) for r in rr]);policies={
            'numerical_union':[r['numerically_accepted'] for r in rr],
            'nearest_only':[not r['domain']['neighbor_warning'] for r in rr],
            'mahalanobis_only':[not r['domain']['mahalanobis_warning'] for r in rr],
            'range_only':[not r['domain']['range_violations'] for r in rr],
            'require_known_family':[r['known_family'] and r['numerically_accepted'] for r in rr]}
        for policy,mask in policies.items():
            mask=np.asarray(mask,dtype=bool);domains.append(dict(panel=name,policy=policy,n=len(rr),accepted=int(sum(mask)),coverage=float(mask.mean()),full_mae=float(errors.mean()),
                accepted_mae=float(errors[mask].mean()) if mask.any() else None,rejected_mae=float(errors[~mask].mean()) if (~mask).any() else None,
                warning='numerical proximity is not validated support for a novel family'))
    write_json(root/'paired_comparisons.json',pairs);write_json(root/'domain_policies.json',domains)
    # No hyperparameters are altered in response to these comparisons.
    write_json(root/'analysis_receipt.json',dict(controller_sha256=sha(Path(__file__)),source_sha256=sha(root/'primary_family_ridge_predictions.json'),panels=len(panels),new_fits=False))
    print(json.dumps(pairs,indent=2))

if __name__=='__main__':main()
