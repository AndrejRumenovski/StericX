"""Build both protected-engine and final binaries before a timing window."""
import json,tarfile,shutil,subprocess
from common import ROOT,BASE,run,write_json,sha,utc

def main():
    out=BASE/'performance_build';out.mkdir(exist_ok=False);source=out/'baseline_source';source.mkdir()
    archive=BASE/'baseline/production_source.tar'
    with tarfile.open(archive) as t:t.extractall(source,filter='data')
    receipt=run(['cargo','build','--locked','--offline','--release','--bin','stericx','-j','2'],out/'baseline_process',timeout=600,cwd=source,env={'CARGO_TARGET_DIR':str(out/'baseline_target')});assert receipt.get('returncode')==0
    baseline=out/'baseline_stericx';shutil.copyfile(out/'baseline_target/release/stericx',baseline);baseline.chmod(0o755)
    receipt2=run(['cargo','build','--locked','--offline','--release','--bin','stericx','--example','coordination_benchmark','-j','2'],out/'final_process',timeout=600);assert receipt2.get('returncode')==0
    final=out/'final_stericx';shutil.copyfile(ROOT/'target/release/stericx',final);final.chmod(0o755)
    combined=out/'final_combined';shutil.copyfile(ROOT/'target/release/examples/coordination_benchmark',combined);combined.chmod(0o755)
    write_json(out/'receipt.json',dict(utc=utc(),baseline_source_archive_sha256=sha(archive),baseline_binary_sha256=sha(baseline),final_binary_sha256=sha(final),final_combined_sha256=sha(combined),rustc=subprocess.check_output(['rustc','-Vv'],text=True),baseline=receipt,final=receipt2))

if __name__=='__main__':main()
