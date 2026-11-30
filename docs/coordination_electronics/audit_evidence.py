"""Independent source transcription, electronic arithmetic and leakage audits."""
import json,re
from pathlib import Path
import numpy as np
from common import BASE,ROOT,write_json,sha

def main():
    out=BASE/'evidence_audit_v2';out.mkdir(exist_ok=False)
    observations=json.loads((BASE/'lu_ingestion_v2/observations.json').read_text())
    # Names below are transcribed from the original 2008 table, not the XLSX.
    ligands=['P(nBu)3','PBnCy2','PCy3','P(iPr)Cy2','PCy(iPr)2','P(iPr)3','P(sBu)3','PAdCy2','P(tBu)Cy2','P(tBu)(iPr)2','PEt(Ad)2','PCy(tBu)2','P(iPr)(tBu)2','P(tBu)3','PBn(tBu)2','PBn(Ad)2','P(tBu)Ad2']
    names={'p-NO2':'1-bromo-4-nitrobenzene','p-CN':'4-bromobenzonitrile','m-SOMe':'1-bromo-3-(methylsulfinyl)benzene','p-SOMe':'1-bromo-4-(methylsulfinyl)benzene',
        'p-COMe':'4-bromoacetophenone','m-COMe':'3-bromoacetophenone','p-CO2Et':'ethyl 4-bromobenzoate','m-CO2Et':'ethyl 3-bromobenzoate',
        'm-CF3':'1-bromo-3-(trifluoromethyl)benzene','p-CF3':'1-bromo-4-(trifluoromethyl)benzene','m-F':'1-bromo-3-fluorobenzene','p-F':'1-bromo-4-fluorobenzene',
        'H':'bromobenzene','m-Me':'1-bromo-3-methylbenzene','p-Me':'1-bromo-4-methylbenzene','m-OMe':'1-bromo-3-methoxybenzene','p-OMe':'1-bromo-4-methoxybenzene',
        'p-tBu':'1-bromo-4-(tert-butyl)benzene','m-NMe2':'3-bromo-N,N-dimethylaniline','p-NMe2':'4-bromo-N,N-dimethylaniline'}
    original={};text=(BASE/'sources/sonogashira2008_si.txt').read_text()
    for line in text.splitlines():
        tokens=line.split()
        if len(tokens)==18 and tokens[0] in names:
            values=[float(v.replace(',','.')) for v in tokens[1:]]
            for ligand,value in zip(ligands,values):original[names[tokens[0]],ligand]=value
    assert len(original)==340
    differences=[dict(observation_id=r['observation_id'],original=original[r['substrate'],r['ligand']],workbook=r['rate']) for r in observations if r['source_set']==1 and abs(original[r['substrate'],r['ligand']]-r['rate'])>1e-12]
    write_json(out/'original_rates.json',dict(n_original=340,differences=differences,original_pdf_sha256=sha(BASE/'sources/sonogashira2008_si.pdf'),rate_scale='original caption [1000/h^-1] retained; no invented dimensional conversion'))
    # Preserve source conflicts. Do not replace the frozen response with the
    # value that happens to improve model performance.
    # Independent NumPy calculations from the native xTB files, including the
    # separately printed charge and WBO files, rather than Rust's normalized data.
    electronic=[]
    reqs=[json.loads(l) for l in (BASE/'features_v3/requests.jsonl').read_text().splitlines()]
    rows=[json.loads(l)['Ok'] for l in (BASE/'features_v3/results.jsonl').read_text().splitlines()]
    for request,row in zip(reqs,rows):
        source=request.get('electronic')
        if not source:continue
        raw=json.loads(source['json']);features=row['features'];errors=[]
        def check(key,value,tol=1e-11):
            delta=abs(features[key]['value']-float(value));assert delta<tol,(key,delta);errors.append(delta)
        energies=np.asarray(raw['orbital energies/eV']);occup=np.asarray(raw['fractional occupation']);homo=energies[occup>1e-6].max();lumo=energies[occup<=1e-6].min()
        check('electronic.spatial.HOMO',homo);check('electronic.spatial.LUMO',lumo);check('electronic.spatial.gap',lumo-homo)
        # SI definition of Debye and independently fixed atomic dipole SI value.
        check('electronic.dipole',np.linalg.norm(raw['dipole'])*8.4783536198e-30/(1e-21/299792458))
        donor=request['definition'].get('donor_index',request['definition'].get('frame',{}).get('donor_index'))
        charges=np.asarray(raw['partial charges']);check('electronic.donor_charge.gfn2_xtb_atomic',charges[donor])
        job=ROOT/source['provenance']['source'];separate=np.loadtxt(job/'charges');charge_file_error=float(np.max(abs(charges-separate)));assert charge_file_error<1e-7
        wbo=np.loadtxt(job/'wbo');wbo=np.atleast_2d(wbo)
        for i,j,value in wbo:
            i,j=sorted([int(i)-1,int(j)-1]);check(f'electronic.bond_order.wiberg.{i}-{j}',value)
        electronic.append(dict(identity=row['identity'],geometry_sha256=row['geometry_sha256'],n_orbitals=len(energies),n_bonds=len(wbo),n_comparisons=len(errors),max_error=max(errors),charge_sum=float(charges.sum()),separate_charge_file_max_error=charge_file_error))
    write_json(out/'electronic.json',electronic)
    audits=[]
    for directory,dataset in [('models_v1','dataset.json'),('ensemble_models_v1','matched_dataset.json'),('geometry_analysis_v2',None)]:
        d=BASE/directory;obs=json.loads((BASE/('models_v1' if dataset is None else directory)/(dataset or 'dataset.json')).read_text());byid={r['observation_id']:r for r in obs}
        panels=json.loads((d/'panels.json').read_text()) if (d/'panels.json').exists() else None
        for p in d.glob('*_fits.json'):
            fits=json.loads(p.read_text())
            for f in fits:
                tr=set(f['training_ids']);te=set(f['test_ids']);assert not tr&te
                train=[byid[i] for i in tr];test=[byid[i] for i in te]
                if f['split'] in ['family','ligand','branching']:assert not {r['ligand'] for r in train}&{r['ligand'] for r in test}
                if f['split']=='family':assert not {r['family'] for r in train}&{r['family'] for r in test}
                mean_error=None
                if panels:
                    x=np.array([[r['covariate']]+panels[f['panel']][r['ligand']] for r in train]);mean_error=float(np.max(abs(x.mean(axis=0)-f['means'])));assert mean_error<1e-9
                audits.append(dict(file=str(p.relative_to(ROOT)),fold=f['fold'],panel=f['panel'],training_observations=len(tr),test_observations=len(te),training_mean_max_error=mean_error,disjoint=True))
    write_json(out/'leakage.json',audits)
    write_json(out/'summary.json',dict(original_rates=340,rate_disagreements=len(differences),electronic_results=len(electronic),electronic_comparisons=sum(x['n_comparisons'] for x in electronic),model_folds=len(audits),controller_sha256=sha(Path(__file__))))
    print((out/'summary.json').read_text())

if __name__=='__main__':main()
