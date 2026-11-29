"""Readable frozen tables and scientific figures from the complete retained fits."""
import csv,json,shutil
import numpy as np
from common import BASE,DOC,write_json,sha
from modeling import DATASETS
from features import CONVENTIONAL,REGIONAL,ELECTRONIC


def table(path,rows):
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
        for r in rows:w.writerow({k:json.dumps(v,sort_keys=True) if isinstance(v,(dict,list)) else v for k,v in r.items()})


def main():
    out=DOC/'results';out.mkdir(exist_ok=False);figures=DOC/'figures';figures.mkdir(exist_ok=False)
    all_data={d:json.loads((BASE/'models_v2'/(d+'.json')).read_text()) for d in DATASETS}
    metrics=[];predictions=[];paired=[]
    for dataset,r in all_data.items():
        for model,m in r['models'].items():
            metrics.append(dict(dataset=dataset,unit=r['unit'],model=model,method=m['method'],families=r['families'],n_features=m['n_features'],**m['metrics']))
            predictions.extend(dict(dataset=dataset,unit=r['unit'],model=model,**p) for p in m['predictions'])
        paired.extend(dict(dataset=dataset,unit=r['unit'],comparison=k,**v) for k,v in r['paired'].items())
    table(out/'model_metrics.csv',metrics);table(out/'predictions.csv',predictions);table(out/'paired_comparisons.csv',paired)
    observations=json.loads((BASE/'ingestion_v2/observations.json').read_text());table(out/'observations.csv',observations)
    table(out/'model_exclusions.csv',json.loads((BASE/'models_v2/exclusions.json').read_text()))
    features=json.loads((BASE/'features_complete_v2/features.json').read_text())
    audit={r['ligand_id']:r for r in json.loads((BASE/'structure_audit_v2/audit.json').read_text())}
    columns=dict(B_single=['first_'+f for f in CONVENTIONAL],C_mean=['mean_'+f for f in CONVENTIONAL],
        C_ensemble=[s+'_'+f for s in ['minimum','maximum','mean','population_sd','range'] for f in CONVENTIONAL],
        B_certified=[f+'_certified_total_variant' for f in CONVENTIONAL],
        D_single=['first_'+f for f in CONVENTIONAL]+['certified_first_'+f for f in REGIONAL],
        D_mean=['mean_'+f for f in CONVENTIONAL]+['certified_mean_'+f for f in REGIONAL],
        D_grid_single=['first_'+f for f in CONVENTIONAL]+['grid_first_'+f for f in REGIONAL],
        E_single=['first_'+f for f in CONVENTIONAL]+[f'ball_{r}_percent' for r in [3.,3.5,4.,4.5]]+[f'shell_{a}_{b}_percent' for a,b in [(3,3.5),(3.5,4),(4,4.5)]],
        G_electronic=ELECTRONIC,G_combined=['mean_'+f for f in CONVENTIONAL]+ELECTRONIC)
    feature_rows=[]
    for r in features:
        record=dict(ligand_id=r['ligand_id'],family=audit[r['ligand_id']]['family'],source_status=audit[r['ligand_id']]['status'],n_conformers=r['n_conformers'])
        for panel,names in columns.items():record.update({panel+'__'+k:v for k,v in zip(names,r['features'][panel])})
        feature_rows.append(record)
    table(out/'feature_table.csv',feature_rows)
    write_json(out/'feature_codebook.json',dict(panel_columns=columns,units=dict(sterimol='angstrom',percent_buried_volume='percentage points',pyr_p='dimensionless',
        regional='as suffix: A3 occupied volume or pp regional occupied fraction',radius='percentage points',nbo_P_boltz='elementary charge',fmo_e_homo_boltz='hartree',fmo_e_lumo_boltz='hartree'),
        frame='all three P-neighbor frames; unweighted profile average and invariant regional summaries; no absolute directional registration across unrelated ligands'),exclusive=True)
    table(out/'numerical_comparison.csv',[dict(ligand_id=f['ligand_id'],**n) for f in features for n in f['numerical']])
    quantum=[]
    for name in ['quantum_historical_v2','quantum_new_v1','quantum_solvent_v1']:
        for r in json.loads((BASE/name/'results.json').read_text())['records']:
            quantum.append(dict(source_lane=name,ligand_id=r['ligand_id'],identifier=r['identifier'],energy_hartree=r['energy_hartree'],
                mmff_same_geometry_kcal=r['mmff94_at_xtb_geometry_kcal_mol'],solvent=r['solvent'],converged=r['converged'],accepted=r['accepted'],
                heavy_rms_A=r['geometry_audit']['heavy_atom_rms_angstrom'],wall_s=r['run']['wall_s']))
    table(out/'quantum_energies.csv',quantum)
    for name,source in [('statistical_summary.json','models_v2/summary.json'),('precision_summary.json','precision_results_v1/results.json'),
        ('quantum_summary.json','quantum_results_v1/results.json'),('model_sensitivity.json','model_sensitivity_v2/summary.json'),('data_quality.json','data_quality_v1.json')]:
        shutil.copyfile(BASE/source,out/name)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    titles=['Suzuki chemoselectivity','Heck regioselectivity','PHOSS C assay response','PHOSS D assay yield']
    fig,axes=plt.subplots(2,2,figsize=(11,8),layout='constrained')
    labels=['Mean only','Ensemble (25)','Regional added','Radius added']
    pairs=['C_mean minus B_single','C_ensemble minus B_single','D_single minus B_single','E_single minus B_single']
    for ax,d,title in zip(axes.flat,DATASETS,titles):
        r=all_data[d]
        for y,(pair,label) in enumerate(zip(pairs,labels)):
            s=r['paired'][pair];lo,hi=s['cluster_bootstrap_95'];v=s['delta_rmse']
            ax.plot([lo,hi],[y,y],color='#356b8c',lw=2);ax.scatter([v],[y],color='#1d3f56',s=35,zorder=3)
        ax.axvline(0,color='.4',ls='--',lw=1);ax.set_yticks(range(4),labels);ax.invert_yaxis()
        ax.set_xscale('symlog',linthresh=.1 if 'Niemeyer' in d else 1)
        ax.set_xlabel('ΔRMSE ('+r['unit'].replace('_',' ')+'; symmetric log scale)');ax.set_title(title+f" · n={r['n']}, families={r['families']}")
        ax.grid(axis='x',alpha=.2)
    fig.suptitle('Paired grouped validation: negative favors the added descriptors\n95% cluster resampling intervals of fixed predictions; dependent fits, no multiplicity correction',fontsize=12)
    fig.savefig(figures/'paired_comparisons.png',dpi=180);plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(11,8),layout='constrained')
    for ax,d,title in zip(axes.flat,DATASETS,titles):
        r=all_data[d];all_values=[]
        for panel,label,color in [('B_single','Single','#3d7895'),('C_ensemble','Ensemble','#c57b27'),('D_single','Regional single','#a74c57')]:
            ps=r['models'][panel]['predictions'];y=np.array([p['observed'] for p in ps]);v=np.array([p['predicted'] for p in ps])
            ax.scatter(y,v,label=label,alpha=.75,s=24,color=color);all_values.extend(y);all_values.extend(v)
        low,high=min(all_values),max(all_values);pad=(high-low)*.05
        ax.plot([low-pad,high+pad],[low-pad,high+pad],color='.4',lw=1,ls='--');ax.set_xlim(low-pad,high+pad);ax.set_ylim(low-pad,high+pad)
        ax.set_title(title);ax.set_xlabel('Observed ('+r['unit'].replace('_',' ')+')');ax.set_ylabel('Held-out prediction');ax.grid(alpha=.15)
    axes.flat[0].legend(loc='lower right',fontsize=8)
    fig.suptitle('All held-out predictions, including unphysical extrapolations\nNo clipping or outlier removal',fontsize=12)
    fig.savefig(figures/'heldout_predictions.png',dpi=180);plt.close(fig)
    write_json(out/'manifest.json',dict(source_model_directory='models_v2',models=len(metrics),predictions=len(predictions),
        measured_model_rows=sum(r['n'] for r in all_data.values()),unique_model_ligands=len({v['ligand_id'] for r in all_data.values() for v in r['rows']}),
        files={str(p.relative_to(DOC)):sha(p) for p in [*out.iterdir(),*figures.iterdir()] if p.is_file()}),exclusive=True)
    print('exported',len(metrics),'models',len(predictions),'predictions',flush=True)


if __name__=='__main__':main()
