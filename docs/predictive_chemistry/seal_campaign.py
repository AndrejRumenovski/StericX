"""Seal reviewed reports/controllers and verify the private evidence identity."""
import argparse,json,subprocess
from common import BASE,DOC,ROOT,sha,write_json


def main():
    p=argparse.ArgumentParser();p.add_argument('--verify',action='store_true');a=p.parse_args()
    destination=DOC/'campaign_seal.json'
    if a.verify:
        seal=json.loads(destination.read_text())
        for name,digest in seal['files'].items():assert sha(ROOT/name)==digest,name
        evidence=json.loads((DOC/'evidence_manifest.json').read_text())
        assert sha(ROOT/evidence['archive_path'])==evidence['archive_sha256']
        baseline=json.loads((DOC/'baseline_manifest.json').read_text())
        for name,row in {**baseline['files'],**baseline['historical']}.items():assert sha(ROOT/name)==row['sha256'],name
        print('Campaign seal, private archive, production and historical evidence verified.',flush=True)
        return
    assert json.loads((DOC/'validation_summary.json').read_text())['historical_rows_exact']==128021
    assert (DOC/'restore_verification.json').exists()
    files={str(p.relative_to(ROOT)):sha(p) for p in sorted(DOC.rglob('*')) if p.is_file() and p!=destination
        and not {'target','__pycache__'}.intersection(p.relative_to(DOC).parts)}
    write_json(destination,dict(source_base_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip(),
        source_commit_scope='Commit preceding the final evidence-seal commit; hashes bind every final report and controller without a self-referential commit hash.',
        files=files,external_primary_status='not evaluable; no external scoring',
        accepted_result='Reproducible retrospective associations with mixed outcomes; no general predictive superiority.',
        preservation='Production source and all 128021 historical outputs unchanged; failed calculations and unfavorable models retained.'),exclusive=True)
    print('Sealed',len(files),'report, controller and derived-result files.',flush=True)


if __name__=='__main__':main()
