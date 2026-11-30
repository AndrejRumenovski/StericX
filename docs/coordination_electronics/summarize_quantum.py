"""Audit actual completed calculations and integrate accepted results through Rust."""
import argparse,copy,json
from pathlib import Path
import numpy as np
import stericx
from common import ROOT,BASE,write_json,sha
from ingest_lu import read_xyz
from extract_features import request,audit

def values(result):
    return {k:v['value'] for k,v in result['Ok']['features'].items()}

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False)
    assert (BASE/'dft_v1/results.json').exists(),'Wait for the prospective controller to finish.'
    if (BASE/'ni_parallel_v1').exists():assert (BASE/'ni_parallel_v1/results.json').exists(),'Wait for rescheduled Ni jobs.'
    lu=json.loads((BASE/'lu_ingestion_v2/structures.json').read_text())
    failed=BASE/'pd_source_sp_v1/failed_last_frame.xyz'
    if failed.exists():
        source=next(r for r in lu if r['identity']=='P(iPr)3' and r['representation']=='PdL')
        check=audit(source,failed);check['admitted_as_optimized']=False;check['reason']='Original process timed out; passing structural checks does not establish optimization convergence'
        es,c=read_xyz(failed);mi=es.index('Pd');check['nearest_pd_carbon_angstrom']=min(float(np.linalg.norm(c[mi]-c[i])) for i,e in enumerate(es) if e=='C')
        write_json(out/'failed_pd_geometry_audit.json',check)
    ni=json.loads((BASE/'nickel_comparison_v1/requests.json').read_text())[0]
    paths=sorted((BASE/'dft_v1').glob('*/electronic.json'))+sorted((BASE/'response_refinement_v1').glob('*/electronic.json'))
    if (BASE/'pd_source_sp_v1').exists():paths+=sorted((BASE/'pd_source_sp_v1').glob('*/electronic.json'))
    paths+=sorted(BASE.glob('ni_ciah_*/calculation/electronic.json'))
    paths+=sorted((BASE/'ni_parallel_v1').glob('*/electronic.json'))
    rows=[];requests=[]
    for path in paths:
        e=json.loads(path.read_text());calc=json.loads((path.parent/'calculation.json').read_text());options=calc['options']
        xyz=path.parent/'optimized.xyz' if options['optimize'] else Path(options['xyz'])
        assert sha(xyz)==e['provenance']['geometry_sha256']
        row=dict(path=str(path.relative_to(ROOT)),calculation=calc,electronic_energy_hartree=e['total_energy'],spin_squared=e['spin_squared'])
        if options['optimize'] and not (calc['optimization'] or {}).get('converged'):
            row.update(rust_accepted=False,admission_error='unconverged geometry optimization; electronic convergence alone does not admit an optimized structure');rows.append(row);continue
        if options['identity'].startswith('Lu2022'):
            rep=options['identity'].split(':')[-1];source=copy.deepcopy(next(r for r in lu if r['identity']=='P(iPr)3' and r['representation']==rep))
            row['geometry_audit']=audit(source,xyz)
            if not row['geometry_audit']['accepted']:rows.append(row);continue
            new_geometry=options['optimize'] or xyz==BASE/'dft_v1/PiPr3_free/optimized.xyz'
            source['method_as_printed']='New PBE-D3(BJ)/def2-SVP optimized geometry' if new_geometry else 'Unaltered Lu published geometry; new PBE-D3(BJ)/def2-SVP single point'
            if source['definition'] and options['optimize']:
                source['definition']['origin']='generated_model';source['definition']['provenance']='New PBE-D3(BJ)/def2-SVP optimization from Lu published coordinates'
            req=request(source,xyz)
        else:
            req=copy.deepcopy(ni);assert req['xyz'].encode()==xyz.read_bytes()
            req['definition']['definition']['multiplicity']=options['multiplicity']
            req['definition']['definition']['electronic_state_provenance']=f"Ni(II) established by source; multiplicity {options['multiplicity']} is an explicit new vertical electronic-state hypothesis, not a crystallographic spin measurement"
            req['geometry_provenance']+='; electronic multiplicity is a computational hypothesis, not a diffraction measurement'
            req['certified']=None;req['profile_radii']=[]
            row['geometry_audit']=dict(accepted=True,kind='unaltered experimentally deposited geometry; exact coordinate hash verified')
        req['electronic']=dict(kind='validated_export',result=e)
        result=stericx.molecular_features([req],threads=1)[0]
        row['rust_accepted']='Ok' in result;row['rust_error']=result.get('Err')
        if 'Ok' in result:row['features']=values(result)
        if e['electrostatic_potential']:
            _,coords=read_xyz(xyz);points=np.asarray(e['electrostatic_potential']['points_angstrom'])
            row['esp_nearest_atom_distances_angstrom']=np.min(np.linalg.norm(points[:,None,:]-coords[None,:,:],axis=2),axis=1).tolist()
            row['esp_limit']='fixed Cartesian samples are not rotation-invariant surface descriptors and can approach nuclei; demonstration only, excluded from prediction'
        requests.append(req);rows.append(row)
    write_json(out/'requests.json',requests);write_json(out/'results.json',stericx.molecular_features(requests,threads=1));write_json(out/'audit.json',rows)
    spins=[]
    for xc in ['PBE','TPSSh']:
        r=[x for x in rows if x['calculation']['options']['identity']=='COD:2012029:Ni(dppe)Cl2' and x['calculation']['options']['xc']==xc and x.get('rust_accepted')]
        by={}
        # Prefer the original converged DIIS calculation, otherwise the first
        # accepted bounded CIAH attempt. Selection never uses the energy value.
        for x in sorted(r,key=lambda x:('/ni_ciah_' in x['path'],x['path'])):by.setdefault(x['calculation']['options']['multiplicity'],x)
        if 1 in by and 3 in by:
            delta=by[3]['electronic_energy_hartree']-by[1]['electronic_energy_hartree']
            spins.append(dict(method=xc,sources={str(m):by[m]['path'] for m in [1,3]},selection='original converged DIIS, otherwise first accepted CIAH; never energy-selected',triplet_minus_singlet_hartree=delta,triplet_minus_singlet_ev=delta*27.211386245981,triplet_spin_squared=by[3]['spin_squared'],definition='vertical electronic-energy difference at fixed crystal geometry; not adiabatic, thermal or solution free energy; no SCF-stability/ground-state proof'))
    write_json(out/'spin_sensitivity.json',spins)
    registry=json.loads((BASE/'features_v3/registry.json').read_text());features=[json.loads(l) for l in (BASE/'features_v3/results.jsonl').read_text().splitlines()]
    sol=json.loads((BASE/'solvent_sensitivity_v1/features.json').read_text());requests=json.loads((BASE/'solvent_sensitivity_v1/requests.json').read_text());diff=[]
    for req,result in zip(requests,sol):
        rep=req['identity'].split(':')[-1];i=next(i for i,r in enumerate(registry) if r['lane']=='xtb_opt_v1' and r['identity']=='P(iPr)3' and r['representation']==rep and r['selection']=='L1')
        av,bv=values(features[i]),values(result)
        diff.append(dict(representation=rep,gas=av,alpb_thf=bv,alpb_minus_gas={k:bv[k]-av[k] for k in av.keys()&bv.keys() if av[k] is not None and bv[k] is not None},interpretation='combined relaxation and solvent-model sensitivity, not experimental amine-solvent validation'))
    write_json(out/'solvent_sensitivity.json',diff)
    original_jobs=json.loads((BASE/'dft_v1/results.json').read_text());rescheduled=json.loads((BASE/'ni_parallel_v1/administrative_reschedules.json').read_text()) if (BASE/'ni_parallel_v1/administrative_reschedules.json').exists() else []
    names={Path(r['argv'][r['argv'].index('--output')+1]).name for r in rescheduled}
    actual_jobs=[r for r in original_jobs if r['job']['name'] not in names]
    if (BASE/'ni_parallel_v1/results.json').exists():actual_jobs+=json.loads((BASE/'ni_parallel_v1/results.json').read_text())
    write_json(out/'receipt.json',dict(controller_sha256=sha(Path(__file__)),binding_sha256=sha(Path(stericx._native.__file__)),exports=len(paths),accepted=sum(r.get('rust_accepted',False) for r in rows),actual_process_failures=[r for r in actual_jobs if r['receipt'].get('returncode')!=0],administrative_reschedules=rescheduled,solver_pilot_receipts=[json.loads(p.read_text()) for p in BASE.glob('ni_ciah_*/process/receipt.json')]))
    print((out/'receipt.json').read_text())

if __name__=='__main__':main()
