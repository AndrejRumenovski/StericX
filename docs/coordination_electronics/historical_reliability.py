"""Retain historical raw predictions; attach native AD and fit fractional means."""
import json,time
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
import stericx
from common import ROOT,BASE,sha,write_json,utc
from modeling import metrics,ALPHAS

class FractionalLogit:
    def __init__(self,alpha):self.alpha=alpha
    def fit(self,x,y):
        assert np.isfinite(y).all() and ((0<=y)&(y<=1)).all()
        self.scaler=StandardScaler().fit(x);z=np.column_stack([np.ones(len(x)),self.scaler.transform(x)])
        def objective(b):
            eta=z@b;penalty=self.alpha*np.dot(b[1:],b[1:])/2
            loss=np.sum(np.logaddexp(0,eta)-y*eta)+penalty
            gradient=z.T@(expit(eta)-y)+np.r_[0,self.alpha*b[1:]]
            return loss,gradient
        result=minimize(objective,np.zeros(z.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':2000,'ftol':1e-12,'gtol':1e-8})
        if not result.success:raise ValueError(result.message)
        self.coef=result.x;return self
    def predict(self,x):return expit(np.column_stack([np.ones(len(x)),self.scaler.transform(x)])@self.coef)

def main():
    old=ROOT/'.stericx/predictive_chemistry';out=BASE/'historical_reliability_v1';out.mkdir(exist_ok=False)
    features={r['ligand_id']:r for r in json.loads((old/'features_complete_v2/features.json').read_text())};audit={r['ligand_id']:r for r in json.loads((old/'structure_audit_v2/audit.json').read_text())}
    write_json(out/'prefit_lock.json',dict(utc=utc(),controller_sha256=sha(Path(__file__)),features_sha256=sha(old/'features_complete_v2/features.json'),
        historical_predictions='models_v2; B_single/C_mean/D_single; immutable raw predictions with new domain diagnostics',
        bounded_model='fractional logistic mean, Bernoulli quasi likelihood plus L2; endpoints permitted; no trials or binomial sampling precision claimed',
        bounded_datasets=['PHOSS_C','PHOSS_D'],bounded_panel='B_single',alphas=ALPHAS,validation='outer family; inner family macro-MAE; train-only scaling; no pseudocount or clipping'))
    rows=[];summaries=[];bounded=[];fits=[]
    for dataset in ['Niemeyer2016_Suzuki_author','Niemeyer2016_Heck','PHOSS_C','PHOSS_D']:
        source=json.loads((old/'models_v2'/f'{dataset}.json').read_text());observations={r['observation_id']:r for r in source['rows']}
        for panel in ['B_single','C_mean','D_single']:
            model=source['models'][panel];predictions={r['observation_id']:r for r in model['predictions']};results=[]
            def point(i):
                mid=observations[i]['ligand_id'];return dict(identity=str(mid),family=audit[mid]['family'],values=features[mid]['features'][panel])
            for fold in model['folds']:
                domain=stericx.assess_feature_domain([f'{panel}:{i}' for i in range(len(point(fold['train_ids'][0])['values']))],[point(i) for i in fold['train_ids']],[point(i) for i in fold['test_ids']])
                for i,d in zip(fold['test_ids'],domain['assessments']):
                    assert 'Ok' in d,d;r=predictions[i];results.append(dict(dataset=dataset,panel=panel,**r,domain=d['Ok'],accepted=not d['Ok']['numerical_abstention']))
            accepted=[r for r in results if r['accepted']];rows+=results
            summaries.append(dict(dataset=dataset,panel=panel,n=len(results),coverage=len(accepted)/len(results),metrics=metrics([r['observed'] for r in results],[r['predicted'] for r in results]),accepted_metrics=metrics([r['observed'] for r in accepted],[r['predicted'] for r in accepted]),extremes=sorted(results,key=lambda r:abs(r['predicted']),reverse=True)[:2]))
        if dataset not in ['PHOSS_C','PHOSS_D']:continue
        ids=sorted(observations);y=np.array([observations[i]['value']/100 for i in ids]);x=np.array([point(i)['values'] for i in ids])
        # Explicitly choose B_single, independently of the previous loop's panel.
        x=np.array([features[observations[i]['ligand_id']]['features']['B_single'] for i in ids]);groups=np.array([audit[observations[i]['ligand_id']]['family'] for i in ids])
        for group in sorted(set(groups)):
            train=groups!=group;test=~train;scores=[]
            for alpha in ALPHAS:
                losses=[]
                for inner in sorted(set(groups[train])):
                    tr=train&(groups!=inner);va=train&(groups==inner);fit=FractionalLogit(alpha).fit(x[tr],y[tr]);losses.append(np.mean(abs(fit.predict(x[va])-y[va])))
                scores.append((float(np.mean(losses)),alpha))
            alpha=min(scores)[1];model=FractionalLogit(alpha).fit(x[train],y[train]);p=model.predict(x[test])
            fits.append(dict(dataset=dataset,held_out_family=group,alpha=alpha,inner_scores=scores,coefficients=model.coef.tolist(),scaler_mean=model.scaler.mean_.tolist(),scaler_scale=model.scaler.scale_.tolist(),train_ids=np.array(ids)[train].tolist(),test_ids=np.array(ids)[test].tolist()))
            for i,actual,pred in zip(np.array(ids)[test],y[test],p):bounded.append(dict(dataset=dataset,observation_id=i,family=group,observed=float(actual*100),predicted=float(pred*100),bounded_by_model=True))
    write_json(out/'historical_predictions_with_domains.json',rows);write_json(out/'summary.json',summaries)
    write_json(out/'fractional_predictions.json',bounded);write_json(out/'fractional_fits.json',fits)
    write_json(out/'fractional_summary.json',{dataset:metrics([r['observed'] for r in bounded if r['dataset']==dataset],[r['predicted'] for r in bounded if r['dataset']==dataset]) for dataset in ['PHOSS_C','PHOSS_D']})
    print(json.dumps(dict(historical_predictions=len(rows),bounded_predictions=len(bounded),extremes=[dict(dataset=r['dataset'],prediction=r['predicted'],flagged=not r['accepted']) for r in rows if abs(r['predicted'])>100])))

if __name__=='__main__':main()
