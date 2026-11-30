"""Independent NumPy reference arithmetic for actual canonical QC exports."""
import argparse,json,subprocess
from pathlib import Path
import numpy as np
from common import ROOT,BASE,write_json,sha

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False)
    paths=[ROOT/'tests/data/electronic/water_pyscf.json',ROOT/'tests/data/electronic/oh_pyscf.json']
    paths+=sorted((BASE/'dft_v1').glob('*/electronic.json'))
    paths+=sorted((BASE/'response_refinement_v1').glob('*/electronic.json'))
    paths+=sorted((BASE/'pd_source_sp_v1').glob('*/electronic.json'))
    paths+=sorted(BASE.glob('ni_ciah_*/calculation/electronic.json'))
    paths+=sorted((BASE/'ni_parallel_v1').glob('*/electronic.json'))
    sources=[json.loads(p.read_text()) for p in paths]
    payload=''.join(json.dumps(s)+'\n' for s in sources)
    proc=subprocess.run([str(ROOT/'target/release/examples/electronic_reference')],input=payload,text=True,capture_output=True,check=True)
    parsed=[json.loads(l) for l in proc.stdout.splitlines()];write_json(out/'rust_results.json',parsed);audit=[]
    for path,s,r in zip(paths,sources,parsed):
        base=dict(path=str(path.relative_to(ROOT)),sha256=sha(path),scf_converged=s['converged'])
        if 'Err' in r:
            audit.append({**base,'accepted':False,'rust_error':r['Err'],'raw_polarizability':s['polarizability']});continue
        raw,d=r['Ok'];errors=[]
        def check(a,b):
            a=np.asarray(a);b=np.asarray(b);error=float(np.max(abs(a-b)));assert np.allclose(a,b,atol=1e-12,rtol=1e-12),(path,error);errors.append(error)
        factor=27.211386245981 if s['orbital_energy_unit']=='hartree' else 1.
        for o,f in zip(s['orbitals'],d['frontier']):
            occ=np.asarray(o['occupations']);en=np.asarray(o['energies'])*factor;h=en[occ>1e-6].max();l=en[occ<=1e-6].min()
            check([h,l,l-h],[f['homo_ev'],f['lumo_ev'],f['gap_ev']]);assert o['channel']==f['channel']
        mu=np.asarray(s['dipole']['vector'])*(8.4783536198e-30/(1e-21/299792458) if s['dipole']['unit']=='atomic_unit' else 1.)
        check(mu,d['dipole_debye']);check(np.linalg.norm(mu),d['dipole_magnitude_debye'])
        if s['polarizability']:
            tensor=np.asarray(s['polarizability']['tensor'])*(.529177210544**3 if s['polarizability']['unit']=='atomic_unit' else 1.)
            check(np.trace(tensor)/3,d['isotropic_polarizability_angstrom3'])
            # Trace/Frobenius identity is independently evaluated with NumPy.
            # The common three-off-diagonal shortcut assumes exact symmetry,
            # unlike a real finite-field tensor accepted within a tolerance.
            anisotropy=np.sqrt(1.5*np.einsum('ij,ij',tensor,tensor)-.5*np.trace(tensor)**2)
            check(anisotropy,d['anisotropy_polarizability_angstrom3'])
        else:assert d['isotropic_polarizability_angstrom3'] is None
        if s['electrostatic_potential']:
            values=s['electrostatic_potential']['values_hartree_per_e'];check([min(values),max(values),np.mean(values)],[d['esp_min_hartree_per_e'],d['esp_max_hartree_per_e'],d['esp_mean_hartree_per_e']])
        for c in s['charges']:assert abs(sum(c['values_e'])-s['provenance']['formal_charge'])<1e-7
        assert raw['atomic_numbers']==s['atomic_numbers'] and raw['atom_labels']==s['atom_labels'] and raw['charges']==s['charges']
        assert raw['provenance']==s['provenance'] and raw['total_energy']==s['total_energy']
        audit.append({**base,'accepted':True,'n_arithmetic_checks':len(errors),'max_arithmetic_error':max(errors),'derived':d,'charge_sums':[sum(c['values_e']) for c in s['charges']]})
    write_json(out/'audit.json',audit);write_json(out/'receipt.json',dict(exports=len(paths),accepted=sum(r['accepted'] for r in audit),rejected=sum(not r['accepted'] for r in audit),controller_sha256=sha(Path(__file__)),binary_sha256=sha(ROOT/'target/release/examples/electronic_reference')))
    print((out/'receipt.json').read_text())

if __name__=='__main__':main()
