"""Actual external PySCF calculations and a strict, versioned Rust import contract.

CLI requires charge/multiplicity and molecular identity. This is an adapter around
PySCF, not a StericX quantum solver. Unconverged results are saved and rejected by Rust.
"""
import argparse
import json
import time
from pathlib import Path
import numpy as np
import pyscf
from pyscf import gto,dft,lib
from common import sha,write_json


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--xyz',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--charge',type=int,required=True);p.add_argument('--multiplicity',type=int,required=True)
    p.add_argument('--identity',required=True);p.add_argument('--xc',default='PBE');p.add_argument('--basis',default='def2-svp')
    p.add_argument('--dispersion',choices=['none','d3bj'],default='none')
    p.add_argument('--optimize',action='store_true');p.add_argument('--response',action='store_true')
    p.add_argument('--threads',type=int,default=2);p.add_argument('--field',type=float,default=1e-4)
    p.add_argument('--solvent',choices=['gas','thf'],default='gas')
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);lib.num_threads(a.threads)
    assert a.multiplicity>0 and a.field>0
    xyz=a.xyz.read_text();lines=xyz.splitlines();assert int(lines[0])==len(lines[2:])
    atoms='\n'.join(lines[2:]);elements=[l.split()[0] for l in lines[2:]]
    # def2 ECP is explicitly used for Pd; first-row Ni remains all-electron.
    ecp={'Pd':'def2-svp'} if 'Pd' in elements else {}
    mol=gto.M(atom=atoms,unit='Angstrom',basis=a.basis,ecp=ecp,charge=a.charge,spin=a.multiplicity-1,
              verbose=4,max_memory=2000,output=str(a.output/'pyscf.log'))
    def build(m):
        mf=(dft.RKS(m) if a.multiplicity==1 else dft.UKS(m)).density_fit()
        mf.xc=a.xc;mf.grids.level=3;mf.conv_tol=1e-9;mf.max_cycle=100
        if a.solvent=='thf':
            mf=mf.ddCOSMO();mf.with_solvent.eps=7.4257
        if a.dispersion=='d3bj':
            from dftd3.pyscf import energy
            mf=energy(mf,version='d3bj')
        return mf
    mf=build(mol);start=time.monotonic();optimization=None
    if a.optimize:
        from pyscf.geomopt.geometric_solver import kernel
        converged,optimized=kernel(mf,maxsteps=60,convergence_energy=1e-6,convergence_grms=3e-4,convergence_gmax=4.5e-4,
                                   convergence_drms=1.2e-3,convergence_dmax=1.8e-3)
        optimization=dict(converged=bool(converged),maxsteps=60,minimum_certified=False)
        coords=optimized.atom_coords(unit='Angstrom')
        optimized_xyz=str(len(elements))+'\nPySCF geometry optimization; no frequency minimum certificate\n'+''.join(f'{e} '+' '.join(f'{v:.12f}' for v in r)+'\n' for e,r in zip(elements,coords))
        (a.output/'optimized.xyz').write_text(optimized_xyz)
        mol=optimized;mf=build(mol)
    energy=mf.kernel();dm=mf.make_rdm1();density=dm if dm.ndim==2 else dm.sum(axis=0)
    _,charges=mf.mulliken_pop(mol,dm,verbose=0)
    dipole=mf.dip_moment(mol,dm,unit='AU',verbose=0)
    channels=['spatial'] if dm.ndim==2 else ['alpha','beta']
    energies=[mf.mo_energy] if dm.ndim==2 else mf.mo_energy
    occupations=[mf.mo_occ] if dm.ndim==2 else mf.mo_occ
    result=dict(schema_version=1,provenance=dict(program='PySCF',version=pyscf.__version__,method=a.xc,basis=a.basis,
        ecp='Pd def2-ECP (28 core electrons)' if ecp else 'none',dispersion=a.dispersion,solvent='gas' if a.solvent=='gas' else 'ddCOSMO THF epsilon=7.4257',
        formal_charge=a.charge,multiplicity=a.multiplicity,molecular_identity=a.identity,
        geometry_sha256=sha(a.output/'optimized.xyz' if a.optimize else a.xyz),source=str(a.output/'pyscf.log')),
        converged=bool(mf.converged),atomic_numbers=[gto.charge(e) for e in elements],atom_labels=[f'a{i}' for i in range(len(elements))],
        represented_electrons=mol.nelectron,orbital_representation='restricted_closed_shell' if dm.ndim==2 else 'unrestricted',
        energy_unit='hartree',orbital_energy_unit='hartree',total_energy=float(energy),
        orbitals=[dict(channel=c,energies=np.asarray(e).tolist(),occupations=np.asarray(o).tolist()) for c,e,o in zip(channels,energies,occupations)],
        charges=[dict(scheme='mulliken',values_e=np.asarray(charges).tolist())],
        dipole=dict(vector=np.asarray(dipole).tolist(),unit='atomic_unit',origin_angstrom=[0.,0.,0.],convention='total nuclear-minus-electronic in source Cartesian axes'),
        polarizability=None,electrostatic_potential=None,bond_orders=None,
        spin_squared=None if dm.ndim==2 else float(mf.spin_square()[0]),reported_gap_ev=None)
    response=[]
    if a.response and mf.converged:
        # Independent +/- electric field SCFs. No orbital-only alpha surrogate.
        tensor=np.zeros((3,3));position=mol.intor('int1e_r',comp=3)
        for axis in range(3):
            moments=[]
            for sign in [-1,1]:
                field=build(mol);hcore=field.get_hcore();perturb=sign*a.field*position[axis]
                field.get_hcore=lambda *args,h=hcore,v=perturb:h+v
                e=field.kernel(dm0=dm);moment=field.dip_moment(unit='AU',verbose=0)
                response.append(dict(axis=axis,field_au=sign*a.field,energy_hartree=float(e),converged=bool(field.converged),dipole_au=np.asarray(moment).tolist()))
                moments.append(np.asarray(moment))
            tensor[:,axis]=(moments[1]-moments[0])/(2*a.field)
        if all(x['converged'] for x in response):
            result['polarizability']=dict(tensor=tensor.tolist(),unit='atomic_unit',calculation=f'central finite electric field dipole response; field +/-{a.field} au; raw field SCFs in response.json; tensor not symmetrized')
    # Fixed six-point shell is distinct from the source density-isosurface ESP.
    # Limit this optional demonstration to all-electron systems, avoiding ambiguous
    # near-core pseudopotential ESP conventions.
    if a.response and mf.converged and not ecp:
        donor=next((i for i,e in enumerate(elements) if e=='P'),0)
        origin=mol.atom_coords()[donor];points=np.vstack([origin+3./lib.param.BOHR*sign*np.eye(3)[axis] for axis in range(3) for sign in [-1,1]])
        values=[]
        for point in points:
            with mol.with_rinv_origin(point): attraction=mol.intor('int1e_rinv')
            nuclear=np.sum(mol.atom_charges()/np.linalg.norm(mol.atom_coords()-point,axis=1))
            values.append(float(nuclear-np.einsum('ij,ji',density,attraction)))
        result['electrostatic_potential']=dict(points_angstrom=(points*lib.param.BOHR).tolist(),values_hartree_per_e=values,
            sampling_definition=f'six Cartesian +/- axis points 3 angstrom from atom {donor}; total Coulomb potential for +1e test charge; not a density-isosurface mean')
    write_json(a.output/'electronic.json',result)
    write_json(a.output/'response.json',response)
    write_json(a.output/'calculation.json',dict(input_xyz_sha256=sha(a.xyz),controller_sha256=sha(Path(__file__)),
        options={k:str(v) if isinstance(v,Path) else v for k,v in vars(a).items()},wall_s=time.monotonic()-start,
        optimization=optimization,scf_converged=bool(mf.converged),solution_free_energy=False,minimum_certified=False))
    print(json.dumps(dict(converged=bool(mf.converged),energy_hartree=float(energy),wall_s=time.monotonic()-start)),flush=True)


if __name__=='__main__':main()
