"""Verify coordinate correspondence, then use only Rust for molecular features."""
import argparse,json,subprocess,time,copy
from pathlib import Path
import numpy as np
from rdkit import Chem
from rdkit.Chem import rdDetermineBonds
from common import ROOT,BASE,sha,write_json
from ingest_lu import read_xyz,graph

def connectivity(elements,coords,keep):
    rw=Chem.RWMol();conf=Chem.Conformer(len(keep))
    for local,i in enumerate(keep):rw.AddAtom(Chem.Atom(elements[i]));conf.SetAtomPosition(local,coords[i])
    m=rw.GetMol();m.AddConformer(conf);rdDetermineBonds.DetermineConnectivity(m,useHueckel=False,covFactor=1.3,useVdw=True)
    return {tuple(sorted((keep[b.GetBeginAtomIdx()],keep[b.GetEndAtomIdx()]))) for b in m.GetBonds()}

def audit(original,path):
    elements,initial=read_xyz(ROOT/original['path']);after_elements,coords=read_xyz(path)
    if elements!=after_elements:return dict(accepted=False,reason='element/atom order changed')
    keep=[i for i,e in enumerate(elements) if e!='Pd']
    initial_bonds=connectivity(elements,initial,keep);final_bonds=connectivity(elements,coords,keep)
    distances=[];stereo=[];stereo_ok=True
    ligand_table={r['identity']:r for r in json.loads((BASE/'lu_ingestion_v2/ligands.json').read_text())}
    for mapping in original['mappings']:
        ref=Chem.AddHs(Chem.MolFromSmiles(ligand_table[mapping['identity']]['smiles']));conf=Chem.Conformer(ref.GetNumAtoms())
        for a,b in mapping['reference_to_original'].items():conf.SetAtomPosition(int(a),coords[b])
        ref.AddConformer(conf);Chem.AssignAtomChiralTagsFromStructure(ref,replaceExistingTags=True);Chem.AssignStereochemistry(ref,cleanIt=True,force=True)
        assigned={str(k):v for k,v in Chem.FindMolChiralCenters(ref,includeUnassigned=True)}
        original_stereo={str(k):v for k,v in mapping['stereo_from_geometry'].items()}
        ok=assigned==original_stereo;stereo_ok &=ok;stereo.append(dict(initial=original_stereo,final=assigned,unchanged=ok))
        if original['definition']:
            metal=original['definition']['metal_index']
            distances += [float(np.linalg.norm(coords[i]-coords[metal])) for i in mapping['donor_indices']]
    bond_ok=initial_bonds==final_bonds;distance_ok=all(1.8<d<2.9 for d in distances)
    heavy=[i for i,e in enumerate(elements) if e not in ['H','Pd']];a=initial[heavy]-initial[heavy].mean(0);b=coords[heavy]-coords[heavy].mean(0)
    u,_,vt=np.linalg.svd(a.T@b);rotation=u@np.diag([1,1,np.linalg.det(u@vt)])@vt
    return dict(accepted=bond_ok and distance_ok and stereo_ok,connectivity_unchanged=bond_ok,removed_bonds=sorted(initial_bonds-final_bonds),added_bonds=sorted(final_bonds-initial_bonds),
        donor_distances_angstrom=distances,donor_distance_screen_pass=distance_ok,screen_definition='Pd-P 1.8-2.9 A broad rejection screen, not bond proof',stereochemistry=stereo,
        heavy_ligand_rmsd_angstrom=float(np.sqrt(np.mean(np.sum((a@rotation-b)**2,axis=1)))),minimum_certified=False)

def request(record,path,electronic=None,certified=False,selection=None):
    mapping=record['mappings'][0];donor=mapping['donor_indices'][0];neighbors=mapping['donor_neighbors']
    if record['definition']:
        identity=record['definition']['identity'];definition=dict(kind='metal_complex',definition=record['definition'],selection=selection or dict(kind='ligands',instances=['L1']),frame=dict(donor_index=donor,plane_index=neighbors[0]))
    else:
        identity=f'Lu2022:{record["identity"]}:free';definition=dict(kind='free_ligand',donor_index=donor,neighbors=neighbors,plane_index=neighbors[0])
    if electronic:electronic['provenance']['molecular_identity']=identity
    # Preserve CRLF bytes: Python's universal-newline reader would change the
    # digest on two publisher XYZ files and correctly trigger Rust's binding check.
    return dict(identity=identity,xyz=path.read_bytes().decode(),geometry_provenance=record.get('method_as_printed',record.get('category','explicit source'))+'; '+str(path.relative_to(ROOT)),definition=definition,
        config=dict(sphere_radius=3.5,density=0.001,center_distance=2.28,radii_scale=1.17,include_hydrogens=False),
        certified=dict(absolute_tolerance=0.5,max_cells=12000) if certified else None,profile_radii=[2.5,3.5,4.5] if certified else [],electronic=electronic)

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False)
    requests=[];registry=[];audits=[]
    for lane in ['xtb_single_v2','xtb_opt_v1']:
        for row in json.loads((BASE/lane/'results.json').read_text()):
            record=row['source'];job=ROOT/row['job'];path=job/('xtbopt.xyz' if 'opt' in lane else 'input.xyz')
            check=audit(record,path);audits.append(dict(lane=lane,identity=record['identity'],representation=record['representation'],audit=check))
            if not check['accepted'] or not row['scc_converged'] or row['optimization_converged'] is False:continue
            native=json.loads((job/'xtbout.json').read_text())
            provenance=dict(program='xTB',version=native['xtb version'],method='GFN2-xTB',basis='GFN2 element-specific minimal valence basis',ecp='GFN2 effective core/valence Hamiltonian',dispersion='self-consistent D4 in GFN2',solvent='gas',formal_charge=0,multiplicity=1,molecular_identity='',geometry_sha256=sha(path),source=str(job.relative_to(ROOT)))
            electronic=dict(kind='xtb640',json=(job/'xtbout.json').read_text(),stdout=(job/'process/stdout.txt').read_text(),stderr=(job/'process/stderr.txt').read_text(),exit_code=row['receipt']['returncode'],wbo=(job/'wbo').read_text(),provenance=provenance,atomic_numbers=record['atomic_numbers'],atom_labels=record['atom_labels'])
            feature_record=copy.deepcopy(record)
            if 'opt' in lane:
                feature_record['method_as_printed']='new GFN2-xTB 6.4.0 tight gas-phase optimization from published geometry'
                if feature_record['definition']:
                    feature_record['definition']['origin']='generated_model'
                    feature_record['definition']['provenance']='New GFN2-xTB optimization; original published starting geometry: '+record['definition']['provenance']
            req=request(feature_record,path,electronic,certified=record['identity'] in ['P(iPr)3','P(nBu)3','PCy3'])
            requests.append(req);registry.append(dict(lane=lane,identity=record['identity'],representation=record['representation'],selection='L1',primary_eligible=record['identity']!='P(sBu)3',source_sha256=record['sha256'],coordinate_sha256=sha(path)))
            # Separate all-ligand occupancy: no double-counting overlapping unions.
            if record['representation']=='PdL2':
                requests.append(request(feature_record,path,None,False,dict(kind='all_investigated')));registry.append({**registry[-1],'selection':'all_investigated'})
    write_json(out/'structure_audits.json',audits);write_json(out/'registry.json',registry)
    with (out/'requests.jsonl').open('x') as stream:
        for req in requests:stream.write(json.dumps(req,allow_nan=False)+'\n')
    start=time.monotonic()
    with (out/'requests.jsonl').open() as inp,(out/'results.jsonl').open('x') as result,(out/'stderr.txt').open('x') as err:
        proc=subprocess.run([str(ROOT/'target/release/examples/coordination_features')],stdin=inp,stdout=result,stderr=err,cwd=ROOT,check=False)
    rows=[json.loads(line) for line in (out/'results.jsonl').read_text().splitlines()]
    write_json(out/'receipt.json',dict(returncode=proc.returncode,wall_s=time.monotonic()-start,requests=len(requests),results=len(rows),successes=sum('Ok' in r for r in rows),
        errors=[dict(index=i,error=r['Err']) for i,r in enumerate(rows) if 'Err' in r],controller_sha256=sha(Path(__file__)),binary_sha256=sha(ROOT/'target/release/examples/coordination_features')))
    print((out/'receipt.json').read_text())

if __name__=='__main__':main()
