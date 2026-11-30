"""Experimental chelate geometry, isolated-ligand relaxation and complex relaxation."""
import json,copy
from pathlib import Path
import numpy as np
import stericx
from common import ROOT,BASE,sha,write_json,run,utc
from ingest_lu import read_xyz
from extract_features import connectivity

def main():
    out=BASE/'nickel_comparison_v1';out.mkdir(exist_ok=False);records=json.loads((BASE/'crystals_v3/registry.json').read_text())
    source=records[0];elements,coords=read_xyz(ROOT/source['path']);lig=source['definition']['ligands'][0]['atom_indices']
    free_elements=[elements[i] for i in lig];free_coords=coords[lig];free=out/'isolated_dppe_initial.xyz'
    free.write_text(f'{len(lig)}\nLigand extracted from COD2012029; not experimental free-ligand geometry\n'+''.join(f'{e} '+' '.join(f'{v:.12f}' for v in r)+'\n' for e,r in zip(free_elements,free_coords)))
    write_json(out/'prospective_jobs.json',dict(utc=utc(),starting_crystal=source,charge=0,multiplicity=1,
        complex='Ni(II), d8 singlet hypothesis; GFN2 screening, not spin-ground-state proof',isolated='neutral singlet dppe extracted from bound geometry; crystal conformation is not a free-ligand observation'))
    optimized={};audits=[]
    for name,path in [('isolated_dppe',free),('Ni_dppe',ROOT/source['path'])]:
        job=out/name;job.mkdir();(job/'input.xyz').write_bytes(path.read_bytes())
        receipt=run([str(ROOT/'.stericx/tools/xtb-6.4.0/bin/xtb'),'input.xyz','--gfn','2','--chrg','0','--uhf','0','--opt','tight','--json'],job/'process',timeout=600,cwd=job,env={'OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'})
        stdout=(job/'process/stdout.txt').read_text();after=job/'xtbopt.xyz';converged=receipt.get('returncode')==0 and 'GEOMETRY OPTIMIZATION CONVERGED' in stdout
        es,initial=read_xyz(path);es2,final=read_xyz(after);keep=[i for i,e in enumerate(es) if e not in ['Ni','Cl']]
        graph_ok=es==es2 and connectivity(es,initial,keep)==connectivity(es,final,keep)
        distances=[]
        if name=='Ni_dppe':distances=[float(np.linalg.norm(final[i]-final[0])) for l in source['definition']['ligands'] for i in l['donor_indices']]
        accepted=converged and graph_ok and all(1.7<d<2.8 for d in distances)
        audits.append(dict(name=name,receipt=receipt,converged=converged,ligand_connectivity_unchanged=graph_ok,metal_donor_distances=distances,accepted=accepted,minimum_certified=False))
        if accepted:optimized[name]=after
    write_json(out/'optimization_audits.json',audits)
    config=dict(sphere_radius=3.5,density=.001,center_distance=2.28,radii_scale=1.17,include_hydrogens=False)
    requests=[];registry=[]
    def complex_requests(record,path,origin):
        es,c=read_xyz(path);definition=copy.deepcopy(record['definition']);definition['origin']=origin
        if origin!='experimental':definition['provenance']='New GFN2-xTB tight gas-phase relaxation from '+definition['provenance']
        for donor in definition['ligands'][0]['donor_indices']:
            plane=min((i for i,e in enumerate(es) if e=='C'),key=lambda i:np.linalg.norm(c[i]-c[donor]))
            for selection in ['all_investigated','ancillary','all_non_metal']:
                requests.append(dict(identity=definition['identity'],xyz=path.read_bytes().decode(),geometry_provenance=definition['provenance'],definition=dict(kind='metal_complex',definition=definition,selection=dict(kind=selection),frame=dict(donor_index=donor,plane_index=plane)),config=config,
                    certified=dict(absolute_tolerance=.5,max_cells=12000),profile_radii=[2.5,3.5,4.5],electronic=None))
                registry.append(dict(source=record['identity'],path=str(path.relative_to(ROOT)),origin=origin,donor=donor,selection=selection))
    for r in records:complex_requests(r,ROOT/r['path'],'experimental')
    if 'Ni_dppe' in optimized:complex_requests(source,optimized['Ni_dppe'],'generated_model')
    for label,path in [('extracted_bound',free),*([('optimized_isolated',optimized['isolated_dppe'])] if 'isolated_dppe' in optimized else [])]:
        es,c=read_xyz(path);bonds=connectivity(es,c,list(range(len(es))))
        for donor,e in enumerate(es):
            if e!='P':continue
            neighbors=sorted(next(i for i in b if i!=donor) for b in bonds if donor in b);assert len(neighbors)==3
            requests.append(dict(identity='dppe:neutral:singlet',xyz=path.read_bytes().decode(),geometry_provenance=f'{label}; starts from COD2012029',definition=dict(kind='free_ligand',donor_index=donor,neighbors=neighbors,plane_index=neighbors[0]),config=config,certified=dict(absolute_tolerance=.5,max_cells=12000),profile_radii=[2.5,3.5,4.5],electronic=None))
            registry.append(dict(source='dppe',path=str(path.relative_to(ROOT)),origin=label,donor=donor,selection='all ligand atoms'))
    write_json(out/'requests.json',requests);write_json(out/'registry.json',registry)
    results=stericx.molecular_features(requests,threads=2);write_json(out/'results.json',results)
    print(json.dumps(dict(requests=len(requests),successful=sum('Ok' in r for r in results),optimizations=audits)))

if __name__=='__main__':main()
