"""Verify and preserve the final quiet-window evidence without replacing prior runs."""
import json
import subprocess
from pathlib import Path

from archive_campaign import pack
from common import BASE, DOC, ROOT, sha, utc, write_json


def main():
    native = BASE / 'benchmark_controlled_20261207_v1'
    external = BASE / 'external_radius_controlled_20261207_v1'
    quiet = BASE / 'quiet_window_20261207_v1'
    results = DOC / 'results'
    previous = json.loads((results / 'completion_audit.json').read_text())
    for path, expected in previous['evidence_sha256'].items():
        assert sha(ROOT / path) == expected, path
    seal = json.loads((results / 'source_manifest_addendum_v1.json').read_text())
    protected = {p: r for p, r in seal['files'].items()
                 if not p.startswith('docs/coordination_electronics/')}
    assert len(protected) == 170  # 168 production/test/example files plus two root Cargo files.
    for path, record in protected.items():
        assert sha(ROOT / path) == record['sha256'], path
    archived = json.loads((results / 'archive_manifest.json').read_text())
    supplement = json.loads((results / 'performance_supplement_manifest.json').read_text())
    prior_archives = [archived['compact'], archived['local_diagnostics'], supplement['archive']]
    for record in prior_archives:
        assert sha(ROOT / record['path']) == record['sha256'], record['path']

    counts = {}
    journals = {}
    for folder, key, expected_count in [(native, 'attempts', 504), (external, 'runs', 108)]:
        journal = json.loads((folder / 'journal.json').read_text())
        assert journal['complete'] and journal['quiet_endpoints']
        assert len(journal[key]) == expected_count
        for endpoint in ['host_preflight', 'host_postflight']:
            gate = journal[endpoint]
            assert gate['quiet'] and gate['busy_core_equivalents'] <= .15
            assert gate['io_wait_core_equivalents'] <= .05
        for path, expected in journal['bindings'].items():
            assert sha(Path(path)) == expected, path
        for trial in journal[key]:
            assert trial['status'] == 'passed' and trial['metrics']['returncode'] == 0
            metrics = trial['metrics']
            raw = Path(metrics['raw_metrics']['path'])
            assert sha(raw) == metrics['raw_metrics']['sha256'], raw
            for stream in ['stdout', 'stderr']:
                assert sha(raw.parent / (stream + '.txt')) == metrics['raw_' + stream + '_sha256']
            if 'scientific' in trial:
                assert sha(Path(trial['scientific']['path'])) == trial['scientific']['sha256']
            if key == 'runs':
                assert trial['scientific_values_exact_to_admitted_tool_reference']
        counts[folder.name] = dict(total=len(journal[key]), measured=sum(not r['warmup'] for r in journal[key]))
        journals[folder.name] = dict(sha256=sha(folder / 'journal.json'),
                                   gates={k: journal[k] for k in ['host_preflight', 'host_postflight']})
    analysis = json.loads((native / 'analysis.json').read_text())
    assert analysis['journal_sha256'] == sha(native / 'journal.json') and len(analysis['rows']) == 28
    plan = json.loads((quiet / 'pause_plan.json').read_text())
    guard = json.loads((quiet / 'guard.json').read_text())
    restored = json.loads((quiet / 'restoration_verified.json').read_text())
    assert plan['explicit_user_authorization']
    assert guard['status'] == 'restored' and not guard['restore_failures']
    assert sha(quiet / 'pause_plan.json') == guard['plan_sha256']
    assert sha(quiet / 'controller.py') == guard['controller_sha256']
    assert restored['status'] == 'all_same_processes_resumed'
    for expected, actual in zip(plan['targets'], restored['actual'], strict=True):
        assert all(expected[k] == actual[k] for k in ['pid', 'name', 'start_ticks', 'exe', 'uid'])
        assert actual['state'] not in ['T', 't', 'Z']

    for source, destination in [(native / 'analysis.json', 'benchmark_controlled_20261207.json'),
                                (external / 'journal.json', 'external_radius_controlled_20261207.json')]:
        with (results / destination).open('xb') as stream:
            stream.write(source.read_bytes())
    audit = dict(utc=utc(), source_head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                 preceding_audit_sha256=sha(results / 'completion_audit.json'),
                 production_and_test_files_unchanged_since_seal=168,
                 root_cargo_files_unchanged_since_seal=2,
                 prior_evidence_and_archives_unchanged=True, controlled_executions=612,
                 counts=counts, journals=journals, applications_restored=True,
                 restoration_receipt_sha256=sha(quiet / 'restoration_verified.json'),
                 all_feasible_requirements_complete=True,
                 interpretation='Closes phase 19 with explicit approval, unchanged gates and all trials. Earlier scientific limitations, unavailable external transfer and platform/method limitations remain unchanged.',
                 controller_sha256=sha(Path(__file__)))
    write_json(results / 'completion_audit_final_20261207.json', audit)

    closure = BASE / 'controlled_closure_20261207_v1'
    all_files = sorted(p for folder in [native, external, quiet, closure] for p in folder.rglob('*') if p.is_file())
    compact_files = {p for p in all_files if p.suffix == '.json' or not p.is_relative_to(native)}
    compact_files.update(DOC / p for p in ['archive_controlled_evidence.py', 'quiet_window_guard.py',
                                         'controlled_benchmarks.py', 'external_radius_benchmark.py', 'summarize_performance.py'])
    compact_files.add(results / 'completion_audit_final_20261207.json')
    compact = pack(results / 'controlled_evidence_20261207.tar.gz', sorted(compact_files))
    local = BASE / 'controlled_archive_20261207_v1'
    local.mkdir(exist_ok=False)
    complete = pack(local / 'diagnostic_evidence.tar.gz', all_files)
    write_json(results / 'controlled_archive_manifest_20261207.json', dict(
        utc=utc(), compact=compact, local_diagnostics=complete,
        prior_archives_verified_unchanged=prior_archives,
        scope='All 612 controlled executions, quiet gates, bindings, resources, authorization, failed initial I/O readiness and verified process restoration. Compact bundle excludes only native non-JSON streams; full raw streams remain in the local archive and are hash-bound in each trial.',
        controller_sha256=sha(Path(__file__))))
    print(json.dumps(dict(audit=audit['all_feasible_requirements_complete'], compact=compact, local=complete), indent=2))


if __name__ == '__main__':
    main()
