"""Free local PBE/def2-SVP single points, separately from xTB optimizations."""
import argparse,json,time
from pathlib import Path
from common import BASE,ROOT,write_json,run_logged,sha


def worker(xyz,out):
    import pyscf
    from pyscf import gto,dft,lib
    lib.num_threads(2)
    lines=xyz.read_text().splitlines();atoms='\n'.join(lines[2:])
    start=time.monotonic()
    molecule=gto.M(atom=atoms,basis='def2-svp',unit='Angstrom',charge=0,spin=0,
        verbose=4,output=str(out/'pyscf.log'),max_memory=2000)
    mf=dft.RKS(molecule).density_fit();mf.xc='PBE';mf.grids.level=3
    mf.conv_tol=1e-9;mf.max_cycle=100;mf.chkfile=str(out/'wavefunction.chk')
    energy=mf.kernel()
    write_json(out/'result.json',dict(method='PBE',basis='def2-SVP',density_fitting=True,
        auxiliary_basis='PySCF automatically selected def2-SVP RI fitting basis',software='PySCF '+pyscf.__version__,
        geometry_path=str(xyz.relative_to(ROOT)),geometry_sha256=sha(xyz),energy_hartree=float(energy),
        converged=bool(mf.converged),charge=0,multiplicity=1,solvent='gas',grid_level=3,
        scf_energy_tolerance_hartree=1e-9,max_scf_cycles=100,n_basis=molecule.nao_nr(),
        wall_s=time.monotonic()-start,optimization=False,frequency_analysis=False,
        interpretation='Electronic single-point refinement on xTB geometry; neither an optimized DFT minimum nor solution free energy'),exclusive=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('--worker',type=Path);p.add_argument('--out',type=Path);a=p.parse_args()
    if a.worker:worker(a.worker,a.out);return
    out=BASE/'dft_new_v1';out.mkdir(exist_ok=False)
    requests=json.loads((BASE/'generated_new_v1/xtb_requests.json').read_text())[:2]
    jobs=[]
    for q in requests:
        for item in q['files'][:2]:
            work=BASE/'quantum_new_v1'/q['id']/item['identifier'].replace(':','_')
            row=json.loads((work/'result.json').read_text());assert row['accepted']
            jobs.append(dict(ligand_id=q['ligand_id'],identifier=item['identifier'],xyz=str((work/'xtbopt.xyz').relative_to(ROOT))))
    write_json(out/'selection.json',jobs,exclusive=True)
    for j in jobs:
        work=out/j['identifier'].replace(':','_');work.mkdir()
        receipt=run_logged(['/tmp/stericx-predictive-qc-py312/bin/python',Path(__file__).resolve(),
            '--worker',ROOT/j['xyz'],'--out',work],work/'logs',timeout=3600,
            env={'OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'1'})
        print(j['identifier'],receipt.get('returncode'),receipt['wall_s'],flush=True)


if __name__=='__main__':main()
