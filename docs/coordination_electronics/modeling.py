"""Fixed matched panels, nested grouped regression, native training-only domains."""
import argparse,json,time,warnings
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge,LinearRegression,ElasticNet,HuberRegressor
from sklearn.cross_decomposition import PLSRegression
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from rdkit import Chem,DataStructs
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold
import stericx
from common import ROOT,BASE,DOC,sha,write_json,utc

ALPHAS=[.01,.1,1.,10.,100.,1000.]
STERIC=['steric.L','steric.B1','steric.B5','steric.grid_vbur']
ELECTRONIC=['electronic.spatial.HOMO','electronic.spatial.LUMO','electronic.donor_charge.gfn2_xtb_atomic']
def family(name):return 'adamantyl' if 'Ad' in name else 'cyclohexyl' if 'Cy' in name else 'acyclic'
def metrics(y,p):
    y=np.asarray(y);p=np.asarray(p);r=p-y
    if not len(y):return dict(n=0,mae=None,rmse=None,r2=None,bias=None)
    sst=np.sum((y-y.mean())**2)
    return dict(n=len(y),mae=float(np.mean(abs(r))),rmse=float(np.sqrt(np.mean(r*r))),r2=float(1.-np.sum(r*r)/sst) if sst>0 else None,bias=float(np.mean(r)))
def estimator(kind,alpha,p):
    if kind=='ridge':model=Ridge(alpha=alpha)
    elif kind=='ols':model=LinearRegression()
    elif kind=='elastic_net':model=ElasticNet(alpha=alpha,l1_ratio=.5,max_iter=20000,tol=1e-8)
    elif kind=='pls':model=PLSRegression(n_components=min(2,p),scale=False)
    elif kind=='huber':model=HuberRegressor(alpha=.0001,max_iter=2000)
    elif kind=='gpr':model=GaussianProcessRegressor(kernel=RBF(length_scale=1.,length_scale_bounds='fixed'),alpha=.1,optimizer=None,normalize_y=True,random_state=20261130)
    else:raise ValueError(kind)
    return make_pipeline(StandardScaler(),model)
def tune_fit(kind,x,y,groups):
    candidates=ALPHAS if kind in ['ridge','elastic_net'] else [1.]
    scores=[]
    for alpha in candidates:
        losses=[]
        for g in sorted(set(groups)):
            test=groups==g;train=~test
            if not train.any():continue
            model=estimator(kind,alpha,x.shape[1]);model.fit(x[train],y[train]);pred=np.asarray(model.predict(x[test])).reshape(-1)
            losses.append(float(np.mean(abs(pred-y[test]))))
        if not losses:raise ValueError('fewer than two inner groups')
        scores.append((float(np.mean(losses)),alpha))
    chosen=min(scores)[1];model=estimator(kind,chosen,x.shape[1]);model.fit(x,y)
    return model,dict(alpha=chosen,inner_group_mae=[dict(alpha=a,mae=s) for s,a in scores])
def split_masks(observations,mode):
    if mode=='published_transfer':return [('source_set_1_to_2',np.array([r['source_set']==1 for r in observations]),np.array([r['source_set']==2 for r in observations]))]
    key={'family':'family','ligand':'ligand','branching':'branching','substrate':'substrate'}[mode]
    groups=np.array([r[key] for r in observations]);return [(g,groups!=g,groups==g) for g in sorted(set(groups))]

def prepare():
    source=BASE/'lu_ingestion_v2';ligands={r['identity']:r for r in json.loads((source/'ligands.json').read_text())}
    obs=json.loads((source/'observations.json').read_text());subs=json.loads((source/'substrates.json').read_text())
    cov={(r['source_set'],r['name']):r['published_predicted_oa_kjmol'] for r in subs}
    features=BASE/'features_v2';registry=json.loads((features/'registry.json').read_text());results=[json.loads(l) for l in (features/'results.jsonl').read_text().splitlines()]
    native={}
    for key,row in zip(registry,results):
        if key['lane']=='xtb_single_v2' and key['selection']=='L1' and key['primary_eligible']:
            assert 'Ok' in row,row
            native[key['identity'],key['representation']]=row['Ok']
    names=sorted({n for n,rep in native if all((n,r) in native for r in ['free','PdL','PdL2'])})
    admitted=[]
    for r in obs:
        if r['ligand'] not in names:continue
        admitted.append({**r,'family':family(r['ligand']),'branching':ligands[r['ligand']]['family'],'covariate':cov[r['source_set'],r['substrate']]})
    def panel(rep,keys):return {name:[native[name,rep]['features'][k]['value'] for k in keys] for name in names}
    panels={'A_covariate':{name:[] for name in names},'B_free':panel('free',STERIC),'B3_free':panel('free',[STERIC[i] for i in [0,1,3]]),
        'C_PdL':panel('PdL',STERIC),'C_PdL2':panel('PdL2',STERIC),'D_free':panel('free',ELECTRONIC),'D_PdL':panel('PdL',ELECTRONIC),'D_PdL2':panel('PdL2',ELECTRONIC),
        'E_free':panel('free',STERIC+ELECTRONIC),'F_PdL':panel('PdL',STERIC+ELECTRONIC),'F_PdL2':panel('PdL2',STERIC+ELECTRONIC)}
    return admitted,panels,ligands

def evaluate(obs,panels,ligands,kind,mode,lane,out):
    y=np.array([r['ln_rate'] for r in obs]);groups=np.array([r['family'] for r in obs]);predictions=[];fits=[];fails=[]
    fingerprints=rdFingerprintGenerator.GetMorganGenerator(radius=2,fpSize=2048)
    fps={n:fingerprints.GetFingerprint(Chem.MolFromSmiles(r['smiles'])) for n,r in ligands.items()}
    scaffolds={n:MurckoScaffold.MurckoScaffoldSmiles(smiles=r['smiles']) for n,r in ligands.items()}
    for fold,train,test in split_masks(obs,mode):
        train_rows=[r for r,t in zip(obs,train) if t];test_rows=[r for r,t in zip(obs,test) if t]
        if mode in ['family','ligand','branching']:assert not ({r['ligand'] for r in train_rows}&{r['ligand'] for r in test_rows})
        for name,panel in panels.items():
            x=np.array([[r['covariate']]+panel[r['ligand']] for r in obs],dtype=float)
            try:
                start=time.monotonic()
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter('always');model,tuning=tune_fit(kind,x[train],y[train],groups[train]);pred=np.asarray(model.predict(x[test])).reshape(-1)
                assert np.isfinite(pred).all()
                transformed=model[0].transform(x[train]);design=np.column_stack([np.ones(train.sum()),transformed]);sv=np.linalg.svd(design,compute_uv=False)
                condition=float(sv[0]/sv[-1]) if sv[-1]>0 else None
                fit=dict(lane=lane,estimator=kind,split=mode,fold=str(fold),panel=name,training_ids=[r['observation_id'] for r in train_rows],test_ids=[r['observation_id'] for r in test_rows],
                    tuning=tuning,means=model[0].mean_.tolist(),scales=model[0].scale_.tolist(),rank=int(np.linalg.matrix_rank(design)),columns=design.shape[1],condition_number=condition,
                    singular_values=sv.tolist(),warnings=[str(w.message) for w in caught],wall_s=time.monotonic()-start)
                if panel[obs[0]['ligand']]:
                    def domain_point(r):return dict(identity=r['ligand'],family=r['family'],values=panel[r['ligand']])
                    domain=stericx.assess_feature_domain([f'{name}:{i}' for i in range(len(panel[obs[0]['ligand']]))],[domain_point(r) for r in train_rows],[domain_point(r) for r in test_rows])
                    fit['domain']=domain['training_domain'];assessments=[d['Ok'] for d in domain['assessments']]
                else:assessments=[None]*len(test_rows)
                # The ridge leverage diagnostic uses the actual fitted design,
                # separate from the unique-ligand domain's covariance proxy.
                alpha=tuning['alpha'] if kind=='ridge' else 0.;penalty=np.diag([0.]+[alpha]*(design.shape[1]-1));inverse=np.linalg.pinv(design.T@design+penalty)
                train_h=np.einsum('ij,jk,ik->i',design,inverse,design);threshold=float(np.quantile(train_h,.95))
                xd=np.column_stack([np.ones(test.sum()),model[0].transform(x[test])]);leverage=np.einsum('ij,jk,ik->i',xd,inverse,xd)
                fit['leverage_threshold']=threshold;fits.append(fit)
                train_ligands=sorted({r['ligand'] for r in train_rows});train_scaffolds={scaffolds[n] for n in train_ligands}
                for r,p,d,h in zip(test_rows,pred,assessments,leverage):
                    predictions.append(dict(lane=lane,estimator=kind,split=mode,fold=str(fold),panel=name,observation_id=r['observation_id'],ligand=r['ligand'],family=r['family'],substrate=r['substrate'],source_set=r['source_set'],observed=r['ln_rate'],prediction=float(p),residual=float(p-r['ln_rate']),
                        domain=d,numerically_accepted=d is None or not d['numerical_abstention'],known_family=r['family'] in set(groups[train]),
                        leverage=float(h),leverage_warning=bool(h>threshold),max_morgan_tanimoto=max(DataStructs.TanimotoSimilarity(fps[r['ligand']],fps[n]) for n in train_ligands),
                        scaffold=scaffolds[r['ligand']],scaffold_novel=scaffolds[r['ligand']] not in train_scaffolds))
            except Exception as error:fails.append(dict(lane=lane,estimator=kind,split=mode,fold=str(fold),panel=name,error=repr(error)))
        if kind=='ridge':
            for baseline in ['A_mean','A_substrate_mean']:
                for r in test_rows:
                    subset=[s['ln_rate'] for s in train_rows if s['substrate']==r['substrate']] if baseline=='A_substrate_mean' else []
                    p=float(np.mean(subset)) if subset else float(y[train].mean())
                    predictions.append(dict(lane=lane,estimator=kind,split=mode,fold=str(fold),panel=baseline,observation_id=r['observation_id'],ligand=r['ligand'],family=r['family'],substrate=r['substrate'],source_set=r['source_set'],observed=r['ln_rate'],prediction=p,residual=p-r['ln_rate'],domain=None,numerically_accepted=True,known_family=r['family'] in set(groups[train])))
    stem=f'{lane}_{mode}_{kind}';write_json(out/(stem+'_predictions.json'),predictions);write_json(out/(stem+'_fits.json'),fits);write_json(out/(stem+'_failures.json'),fails)
    summary=[]
    for name in sorted({r['panel'] for r in predictions}):
        rows=[r for r in predictions if r['panel']==name];accepted=[r for r in rows if r['numerically_accepted']]
        summary.append(dict(lane=lane,estimator=kind,split=mode,panel=name,metrics=metrics([r['observed'] for r in rows],[r['prediction'] for r in rows]),coverage=len(accepted)/len(rows),
            accepted_metrics=metrics([r['observed'] for r in accepted],[r['prediction'] for r in accepted]),known_family_coverage=np.mean([r['known_family'] for r in rows]).item(),
            family_metrics={f:metrics([r['observed'] for r in rows if r['family']==f],[r['prediction'] for r in rows if r['family']==f]) for f in sorted(set(r['family'] for r in rows))},
            max_abs_prediction=max(abs(r['prediction']) for r in rows),failures=len([r for r in fails if r['panel']==name])))
    print(json.dumps(dict(run=stem,predictions=len(predictions),failures=len(fails))),flush=True)
    return summary

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False)
    obs,panels,ligands=prepare()
    write_json(out/'dataset.json',obs);write_json(out/'panels.json',panels)
    write_json(out/'prefit_lock.json',dict(utc=utc(),controller_sha256=sha(Path(__file__)),data_sha256=sha(out/'dataset.json'),panels_sha256=sha(out/'panels.json'),protocol_sha256=sha(DOC/'EXPERIMENTAL_PROTOCOL.md'),amendment_sha256=sha(DOC/'PROTOCOL_AMENDMENTS.md'),
        n_observations=len(obs),n_ligands=len({r['ligand'] for r in obs}),primary='all admitted source-scale ln rates; nested ridge; family holdout',
        sensitivities=['source set1 only; original 2008 supplement verified','leave ligand out','branching groups','substrate holdout; ligand reuse explicitly allowed','published set1 to2 exposed transfer'],
        matched_dimension_control='B3 uses L, B1, vbur fixed before fitting',gpr='RBF fixed length1; normalized y; alpha0.1; no optimizer',inner='leave family out; macro family MAE',domain='native Rust; unique identities; covariance shrinkage0.1; quantile0.95; molecular features only; no substrate pseudo-replication'))
    summary=[]
    for kind in ['ridge','ols','elastic_net','pls','huber','gpr']:summary+=evaluate(obs,panels,ligands,kind,'family','primary',out)
    for mode in ['ligand','branching','substrate','published_transfer']:summary+=evaluate(obs,panels,ligands,'ridge',mode,'secondary',out)
    summary+=evaluate([r for r in obs if r['source_set']==1],panels,ligands,'ridge','family','source1',out)
    write_json(out/'summary.json',summary)

if __name__=='__main__':main()
