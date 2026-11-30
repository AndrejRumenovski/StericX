"""Independent external geometry checks on explicitly exported Rust coordinates.

Run in the preserved Morfeus/DBSTEP environment. No external default radii,
coordinate rounding, L correction, or inferred metal position is substituted.
"""
import argparse,json,time
from pathlib import Path
import numpy as np
from morfeus import Sterimol,BuriedVolume
from dbstep import sterics

def main():
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    cases=[json.loads(l) for l in a.input.read_text().splitlines()];results=[]
    for index,c in enumerate(cases):
        coords=np.array([[0.,0.,0.]]+[list(np.array(x['position'])-c['center']) for x in c['atoms']]);radii=np.array([0.]+[x['radius'] for x in c['atoms']])
        elements=['Ni']+[x['element'] for x in c['atoms']];donor=c['donor_local']+1
        start=time.perf_counter();s=Sterimol(elements,coords.copy(),dummy_index=1,attached_index=donor+1,radii=radii,n_rot_vectors=361)
        morfeus=dict(l=float(s.L_value_uncorrected),b1=float(s.B_1_value),b5=float(s.B_5_value));sterimol_s=time.perf_counter()-start
        axis=coords[donor]/np.linalg.norm(coords[donor]);seed=np.eye(3)[int(np.argmin(abs(axis)))];x=seed-axis*np.dot(seed,axis);x/=np.linalg.norm(x);y=np.cross(axis,x)
        aligned=np.column_stack([coords@x,coords@y,coords@axis]);start=time.perf_counter()
        l,b5,b1,_=sterics.get_classic_sterimol(aligned,radii,['Bq']+elements[1:]);dbstep=dict(l=float(l),b1=float(b1),b5=float(b5));dbstep_s=time.perf_counter()-start
        # Identical represented spheres, independent Morfeus finite grid. The
        # native finite grid rotates to an explicit plane; here totals are
        # compared without claiming equal lattice phases or certified accuracy.
        config=c['config'];scaled=radii*config['radii_scale'];start=time.perf_counter()
        v=BuriedVolume(elements,coords.copy(),metal_index=1,radii=scaled,include_hs=config['include_hydrogens'],radius=config['sphere_radius'],density=config['density'])
        volume_s=time.perf_counter()-start
        results.append(dict(index=index,identity=c['identity'],morfeus=morfeus,dbstep=dbstep,morfeus_vbur=100*float(v.fraction_buried_volume),
            morfeus_sterimol_s=sterimol_s,dbstep_sterimol_s=dbstep_s,morfeus_volume_s=volume_s))
    with a.output.open('x') as f:json.dump(results,f,indent=2,allow_nan=False)

if __name__=='__main__':main()
