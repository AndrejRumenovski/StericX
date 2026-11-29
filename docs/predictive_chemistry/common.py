"""Research-only provenance and process utilities; never overwrite frozen evidence."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import resource
import subprocess
import time

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / 'docs/predictive_chemistry'
BASE = ROOT / '.stericx/predictive_chemistry'


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def write_json(path, data, exclusive=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x' if exclusive else 'w') as stream:
        json.dump(data, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')


def fetch(name, url):
    import requests
    path = BASE / 'sources' / name
    path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path = path.with_name(path.name + '.receipt.json')
    if path.exists() or receipt_path.exists():
        receipt = json.loads(receipt_path.read_text())
        assert receipt['url'] == url
        if path.exists():
            assert sha(path) == receipt['sha256']
        return receipt
    receipt = dict(url=url, path=str(path.relative_to(ROOT)), retrieved_utc=utc())
    try:
        r = requests.get(url, timeout=(20, 120))
        with path.open('xb') as stream:
            stream.write(r.content)
        receipt.update(status=r.status_code, bytes=len(r.content), sha256=sha(path),
                       content_type=r.headers.get('Content-Type'), final_url=r.url)
    except requests.RequestException as exc:
        receipt['error'] = str(exc)
    write_json(receipt_path, receipt, exclusive=True)
    return receipt


def run_logged(argv, folder, timeout=3600, env=None, cwd=None):
    """Retain failed outputs as well as successful ones. Timings are diagnostic."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    record = dict(argv=list(map(str, argv)), started_utc=utc(), timeout_s=timeout,
                  cwd=str(cwd or ROOT), environment_overrides=env or {})
    with (folder / 'stdout.txt').open('w') as stdout, (folder / 'stderr.txt').open('w') as stderr:
        try:
            p = subprocess.run(argv, cwd=cwd or ROOT, stdout=stdout, stderr=stderr,
                               env={**os.environ, **(env or {})}, timeout=timeout)
            record['returncode'] = p.returncode
        except (subprocess.TimeoutExpired, OSError) as exc:
            record['error'] = str(exc)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    record.update(wall_s=time.monotonic()-start,
                  child_user_s=after.ru_utime-before.ru_utime,
                  child_system_s=after.ru_stime-before.ru_stime,
                  cumulative_children_maxrss_kib=after.ru_maxrss)
    write_json(folder / 'receipt.json', record, exclusive=True)
    return record
