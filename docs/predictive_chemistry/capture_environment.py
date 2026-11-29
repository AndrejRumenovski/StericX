"""Freeze dependency versions, executable hashes and source identity."""
import importlib.metadata,json,platform,subprocess,sys
from pathlib import Path
from common import BASE,DOC,ROOT,sha,write_json


def main():
    out=BASE/'environment_v1';out.mkdir(exist_ok=False)
    packages={d.metadata['Name']:d.version for d in importlib.metadata.distributions()}
    qc=Path('/tmp/stericx-predictive-qc-py312/bin/python')
    qc_packages=json.loads(subprocess.check_output([qc,'-c',"import importlib.metadata,json;print(json.dumps({d.metadata['Name']:d.version for d in importlib.metadata.distributions()}))"]))
    commands={name:subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True).stdout.strip() for name,cmd in {
        'rustc':['rustc','--version','--verbose'],'cargo':['cargo','--version'],
        'git':['git','rev-parse','HEAD'],'cpu':['lscpu'],
        'xtb':[str(ROOT/'.stericx/tools/xtb-6.4.0/bin/xtb'),'--version'],
    }.items()}
    binary=BASE/'reproduction_v1/target/release/stericx-predictive-observer'
    record=dict(python=sys.version,platform=platform.platform(),analysis_packages=packages,qc_packages=qc_packages,commands=commands,
        executables={str(p):sha(p) for p in [binary,ROOT/'.stericx/tools/xtb-6.4.0/bin/xtb',Path(sys.executable).resolve(),qc.resolve()]},
        dependencies='Rust Cargo.lock files are committed. Python versions below are exact installed metadata, not a claim of cross-platform bitwise reproducibility.',
        seeds=dict(current=20261129,historical_generated=20261124))
    write_json(out/'environment.json',record,exclusive=True)
    write_json(DOC/'environment.json',record,exclusive=True)
    for name,ps in [('requirements-analysis.txt',packages),('requirements-qc.txt',qc_packages)]:
        (DOC/name).write_text(''.join(f'{k}=={v}\n' for k,v in sorted(ps.items(),key=lambda t:t[0].lower())))


if __name__=='__main__':main()
