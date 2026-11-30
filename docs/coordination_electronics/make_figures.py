"""Static scientific figures from preserved results; no refitting."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from common import DOC,BASE

def main():
    out=DOC/'figures';out.mkdir(exist_ok=True)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.hashsalt':'stericx-coordination-20261130','figure.dpi':140})
    models=json.loads((DOC/'results/models.json').read_text());ensemble=json.loads((DOC/'results/ensemble.json').read_text())
    m={r['panel']:r for r in models if r['lane']=='primary' and r['estimator']=='ridge'};e={r['panel']:r for r in ensemble}
    fig,axes=plt.subplots(2,2,figsize=(12,8.4),layout='constrained')
    names=['A_covariate','B_free','C_PdL','C_PdL2','D_free','E_free','F_PdL','F_PdL2'];labels=['Substrate baseline','Free steric','PdL steric','PdL₂ steric','Free electronic','Free combined','PdL combined','PdL₂ combined']
    ax=axes[0,0];bars=ax.barh(labels,[m[n]['metrics']['rmse'] for n in names],color=['#64748b','#64748b','#007f86','#007f86','#984b18','#007f86','#007f86','#007f86']);ax.invert_yaxis();ax.set_xlabel('RMSE, ln reported rate');ax.set_title('A  Primary family holdout\n390 observations · 16 ligands',loc='left',weight='bold',fontsize=11);ax.set_xlim(0,2.1)
    for b in bars:ax.text(b.get_width()+.03,b.get_y()+b.get_height()/2,f'{b.get_width():.3f}',va='center',fontsize=9)
    ax=axes[0,1];names=['F_generated_first','F_generated_minE','G_electronic_weighted','G_mean'];labels=['First admitted state','Minimum-energy state','Electronic-weighted mean','Unweighted mean'];bars=ax.barh(labels,[e[n]['metrics']['rmse'] for n in names],color=['#64748b','#64748b','#007f86','#ad3026']);ax.invert_yaxis();ax.set_xlabel('RMSE, ln reported rate');ax.set_title('B  Matched ensemble study\n370 observations · 15 ligands',loc='left',weight='bold',fontsize=11);ax.set_xlim(0,6.5)
    for b in bars:ax.text(b.get_width()+.08,b.get_y()+b.get_height()/2,f'{b.get_width():.3f}',va='center',fontsize=9)
    ax=axes[1,0]
    for name,label,color in [('B_free','Free steric','#64748b'),('C_PdL2','PdL₂ steric','#007f86'),('D_free','Free electronic','#984b18'),('F_PdL2','PdL₂ combined','#5d5090')]:
        r=m[name];x=100*r['coverage'];a=r['metrics']['mae'];b=r['accepted_metrics']['mae'];ax.plot([x,x],[a,b],color=color,linewidth=2);ax.scatter([x],[a],facecolors='none',edgecolors=color,s=65);ax.scatter([x],[b],color=color,s=45,label=label)
    ax.set_xlabel('Numerical-domain coverage (%)');ax.set_ylabel('MAE, ln reported rate');ax.set_title('C  Applicability-domain screening\nAbstention is not uniformly beneficial',loc='left',weight='bold',fontsize=11);ax.set_xlim(0,65);ax.set_ylim(.4,1.8);ax.legend(frameon=False,fontsize=9,loc='upper left');ax.text(.04,.05,'Open: all predictions · Filled: accepted\nAll held-out chemical families are novel.',transform=ax.transAxes,fontsize=9)
    ax=axes[1,1];rows=json.loads((BASE/'certificate_refinement_v1/audit.json').read_text())
    for rep,label,color in [('free','Virtual-center free','#64748b'),('PdL','Actual PdL center','#007f86'),('PdL2','PdL₂, one-ligand occupancy','#984b18')]:
        r=next(x for x in rows if x['identity']=='Lu2022:P(iPr)3:'+rep)
        points=r['profile_results'];x=[p['radius_angstrom'] for p in points];y=[p['result']['percent_buried_volume']['estimate'] for p in points];err=[p['result']['percent_buried_volume']['absolute_error_bound'] for p in points]
        ax.errorbar(x,y,yerr=err,marker='o',capsize=4,color=color,label=label)
    ax.set_title('D  Certified profiles · P(iPr)₃\nPublished geometries; different centers',loc='left',weight='bold',fontsize=11);ax.set_xlabel('Sphere radius (Å)');ax.set_ylabel('Occupied sphere volume (%)');ax.set_xticks([2.5,3.5,4.5]);ax.set_ylim(23.5,36.5);ax.legend(frameon=False,fontsize=8,loc='lower right',bbox_to_anchor=(1,.06));ax.text(.03,.02,'Bars: numerical integration bounds only',transform=ax.transAxes,fontsize=9)
    fig.savefig(out/'campaign_evidence.png',dpi=180);fig.savefig(out/'campaign_evidence.svg',metadata={'Date':None});plt.close(fig)

if __name__=='__main__':main()
