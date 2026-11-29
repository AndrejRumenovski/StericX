"""Nested leave-family-out models with training-only preprocessing and saved folds."""
import argparse,json,itertools,time,warnings
from pathlib import Path
import numpy as np
from scipy import stats
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression,Ridge,Lasso,ElasticNet
from sklearn.cross_decomposition import PLSRegression
from sklearn.ensemble import RandomForestRegressor,GradientBoostingRegressor
from common import BASE,ROOT,sha,utc,write_json

SEED=20261129
ALPHAS=[.01,.1,1,10,100,1000]
PANELS=['B_single','C_mean','C_ensemble','B_certified','D_grid_single','D_single','D_mean','E_single','G_electronic','G_combined']
DATASETS=['Niemeyer2016_Suzuki_author','Niemeyer2016_Heck','PHOSS_C','PHOSS_D']


def splits(groups):
    return [(np.flatnonzero(groups!=g),np.flatnonzero(groups==g),str(g)) for g in sorted(set(groups))]


def estimator(method,alpha=None):
    if method=='ridge':m=Ridge(alpha=alpha)
    elif method=='OLS':m=LinearRegression()
    elif method=='lasso':m=Lasso(alpha=alpha,max_iter=50000,tol=1e-8,selection='cyclic')
    elif method=='elastic_net':m=ElasticNet(alpha=alpha,l1_ratio=.5,max_iter=50000,tol=1e-8,selection='cyclic')
    elif method=='PLS2':m=PLSRegression(n_components=2,scale=False,max_iter=1000,tol=1e-8)
    elif method=='random_forest':m=RandomForestRegressor(n_estimators=300,min_samples_leaf=3,random_state=SEED,n_jobs=1)
    elif method=='gradient_boosting':m=GradientBoostingRegressor(n_estimators=100,max_depth=2,learning_rate=.03,random_state=SEED)
    else:raise ValueError(method)
    return make_pipeline(SimpleImputer(strategy='median',keep_empty_features=True),StandardScaler(),m)


def metrics(y,p):
    e=p-y
    def correlation(fn):
        return None if np.ptp(y)==0 or np.ptp(p)==0 else float(fn(y,p).statistic)
    return dict(n=len(y),mae=float(abs(e).mean()),rmse=float(np.sqrt((e*e).mean())),
        r2=None if np.ptp(y)==0 else float(1-(e*e).sum()/((y-y.mean())**2).sum()),
        bias=float(e.mean()),pearson=correlation(stats.pearsonr),spearman=correlation(stats.spearmanr),
        residual_quantiles=np.quantile(e,[0,.05,.25,.5,.75,.95,1]).tolist())


def tune(x,y,groups,method):
    grid=ALPHAS if method=='ridge' else [.001,.01,.1,1,10] if method in ('lasso','elastic_net') else [None]
    if len(grid)==1:return None,[]
    scores=[]
    for alpha in grid:
        errors=[]
        for train,test,group in splits(groups):
            assert not set(groups[train])&set(groups[test])
            model=estimator(method,alpha);model.fit(x[train],y[train])
            errors.extend((model.predict(x[test]).reshape(-1)-y[test])**2)
        scores.append(dict(alpha=alpha,validation_mse=float(np.mean(errors))))
    return min(scores,key=lambda s:(s['validation_mse'],grid.index(s['alpha'])))['alpha'],scores


def evaluate(x,y,groups,ids,method):
    pred=np.full(len(y),np.nan);folds=[];start=time.monotonic()
    for train,test,group in splits(groups):
        assert len(set(ids[train])&set(ids[test]))==0
        assert len(set(groups[train])&set(groups[test]))==0
        row=dict(held_out_family=group,train_ids=ids[train].tolist(),test_ids=ids[test].tolist())
        if method=='mean':p=np.repeat(y[train].mean(),len(test));row['training_mean']=float(y[train].mean())
        else:
            alpha,scores=tune(x[train],y[train],groups[train],method)
            model=estimator(method,alpha)
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter('always');model.fit(x[train],y[train]);p=model.predict(x[test]).reshape(-1)
            row.update(alpha=alpha,inner_scores=scores,warnings=sorted({str(w.message) for w in caught}))
            scale=model.steps[1][1];row['training_scaler_mean']=scale.mean_.tolist();row['training_scaler_scale']=scale.scale_.tolist()
            transformed=model[:-1].transform(x[train]);singular=np.linalg.svd(transformed,compute_uv=False)
            row['effective_rank']=int(np.linalg.matrix_rank(transformed));row['condition_number']=float(singular.max()/singular.min()) if singular.min()>1e-12 else None
            row['heldout_outside_training_feature_range_count']=np.sum((x[test]<np.nanmin(x[train],axis=0))|(x[test]>np.nanmax(x[train],axis=0)),axis=1).tolist()
            if hasattr(model[-1],'coef_'):row['standardized_coefficients']=np.asarray(model[-1].coef_).reshape(-1).tolist()
        pred[test]=p;row['metrics']=metrics(y[test],p);folds.append(row)
    assert np.all(np.isfinite(pred))
    return dict(method=method,n_features=x.shape[1],metrics=metrics(y,pred),folds=folds,
        predictions=[dict(observation_id=str(i),family=str(g),observed=float(a),predicted=float(b),residual=float(b-a)) for i,g,a,b in zip(ids,groups,y,pred)],wall_s=time.monotonic()-start)


def paired(y,b,c,groups):
    clusters=sorted(set(groups));n=len(clusters);rng=np.random.default_rng(SEED)
    sizes=np.array([sum(groups==g) for g in clusters]);be=np.array([np.sum((b[groups==g]-y[groups==g])**2) for g in clusters]);ce=np.array([np.sum((c[groups==g]-y[groups==g])**2) for g in clusters])
    counts=rng.multinomial(n,np.full(n,1/n),size=10000);den=counts@sizes
    draws=np.sqrt((counts@ce)/den)-np.sqrt((counts@be)/den)
    loss=ce-be
    perm=np.array([np.dot(s,loss) for s in itertools.product([-1,1],repeat=n)]) if n<=16 else None
    return dict(delta_rmse=float(np.sqrt(ce.sum()/len(y))-np.sqrt(be.sum()/len(y))),
        cluster_bootstrap_95=np.quantile(draws,[.025,.975]).tolist(),clusters=n,seed=SEED,draws=10000,
        family_squared_error_differences=dict(zip(clusters,loss.tolist())),
        exact_one_sided_family_sign_flip_p=None if perm is None else float(np.mean(perm<=loss.sum()+1e-12)),
        interpretation='Descriptive resampling of fixed cross-fitted predictions, not full-refit sampling uncertainty; overlapping CV fits are dependent; no multiplicity correction')


def main():
    p=argparse.ArgumentParser();p.add_argument('--features',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(exist_ok=False)
    start=time.monotonic();observations=json.loads((BASE/'ingestion_v2/observations.json').read_text())
    audit={r['ligand_id']:r for r in json.loads((BASE/'structure_audit_v2/audit.json').read_text())}
    features={r['ligand_id']:r for r in json.loads(a.features.read_text())}
    config=dict(created_utc=utc(),features_path=str(a.features),features_sha256=sha(a.features),observations_sha256=sha(BASE/'ingestion_v2/observations.json'),
        controller_sha256=sha(Path(__file__)),seed=SEED,primary_status='Registered external-source task remains unavailable; these are separately labeled retrospective secondary datasets',
        panels=PANELS,ridge_alphas=ALPHAS,secondary_models=['OLS','lasso','elastic_net','PLS2','random_forest','gradient_boosting'],
        secondary_scope='B_single and same-dimensional C_mean only',lasso_elastic_alphas=[.001,.01,.1,1,10],elastic_l1_ratio=.5,
        admission='Complete mapped source ensembles; source graph and encoded stereo match; finite outcomes; never outcome-dependent exclusion',
        conditions='Constant within each dataset; A is training mean; no pooled endpoints',
        prediction_intervals='Not estimated: few nonexchangeable families do not justify nominal coverage')
    write_json(a.out/'configuration_lock.json',config,exclusive=True)
    all_results={};excluded=[]
    for dataset in DATASETS:
        rows=[]
        for r in observations:
            if r['dataset']!=dataset:continue
            mid=r['ligand_id'];reason=None
            if r['value'] is None:reason='missing experimental response'
            elif mid not in features:reason='no complete descriptor panel'
            elif audit[mid]['status']=='Conflicting':reason='source-geometry conflict'
            if reason:excluded.append(dict(observation_id=r['observation_id'],reason=reason));continue
            rows.append(r)
        rows.sort(key=lambda r:r['observation_id']);y=np.array([r['value'] for r in rows]);groups=np.array([audit[r['ligand_id']]['family'] for r in rows]);ids=np.array([r['observation_id'] for r in rows])
        assert len({r['ligand_id'] for r in rows})==len(rows)
        result=dict(endpoint=rows[0]['endpoint'],unit=rows[0]['unit'],n=len(rows),families=len(set(groups)),rows=rows,models={})
        result['models']['A_train_mean']=evaluate(np.zeros((len(rows),0)),y,groups,ids,'mean')
        for panel in PANELS:
            x=np.array([features[r['ligand_id']]['features'][panel] for r in rows],dtype=float)
            result['models'][panel]=evaluate(x,y,groups,ids,'ridge')
            print(dataset,panel,result['models'][panel]['metrics']['rmse'],flush=True)
        for method in config['secondary_models']:
            for panel in ['B_single','C_mean']:
                x=np.array([features[r['ligand_id']]['features'][panel] for r in rows],dtype=float)
                result['models'][method+'_'+panel]=evaluate(x,y,groups,ids,method)
        comparisons=[('B_single','C_mean'),('B_single','C_ensemble'),('B_single','D_single'),('C_mean','D_mean'),('B_single','E_single'),('D_grid_single','D_single'),('B_single','B_certified'),('G_electronic','G_combined'),('A_train_mean','B_single')]
        result['paired']={}
        for base,candidate in comparisons:
            b=np.array([r['predicted'] for r in result['models'][base]['predictions']]);c=np.array([r['predicted'] for r in result['models'][candidate]['predictions']])
            result['paired'][candidate+' minus '+base]=paired(y,b,c,groups)
        # Family influence: recompute metric difference after removing each held-out family.
        result['family_influence']={}
        for panel in ['C_mean','C_ensemble','D_single','E_single']:
            b=np.array([r['predicted'] for r in result['models']['B_single']['predictions']]);c=np.array([r['predicted'] for r in result['models'][panel]['predictions']])
            result['family_influence'][panel]={str(g):float(np.sqrt(np.mean((c[groups!=g]-y[groups!=g])**2))-np.sqrt(np.mean((b[groups!=g]-y[groups!=g])**2))) for g in sorted(set(groups))}
        all_results[dataset]=result
        write_json(a.out/(dataset+'.json'),result,exclusive=True)
    write_json(a.out/'exclusions.json',excluded,exclusive=True)
    write_json(a.out/'summary.json',dict(complete=True,wall_s=time.monotonic()-start,
        datasets={k:dict(n=v['n'],families=v['families'],unit=v['unit'],metrics={m:r['metrics'] for m,r in v['models'].items()},paired=v['paired']) for k,v in all_results.items()}),exclusive=True)


if __name__=='__main__':main()
