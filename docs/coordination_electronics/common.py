"""Campaign receipts; original evidence and failed runs are never overwritten."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import resource
import subprocess
import time

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / 'docs/coordination_electronics'
BASE = ROOT / '.stericx/coordination_electronics'


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x') as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')


def run(argv, folder, timeout=3600, env=None, cwd=None):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    record = dict(argv=list(map(str, argv)), started_utc=utc(), timeout_s=timeout,
                  cwd=str(cwd or ROOT), environment_overrides=env or {})
    with (folder / 'stdout.txt').open('w') as out, (folder / 'stderr.txt').open('w') as err:
        try:
            proc = subprocess.run(record['argv'], cwd=cwd or ROOT, stdout=out, stderr=err,
                                  env={**os.environ, **(env or {})}, timeout=timeout)
            record['returncode'] = proc.returncode
        except (subprocess.TimeoutExpired, OSError) as exc:
            record['error'] = str(exc)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    record.update(wall_s=time.monotonic()-start, child_user_s=after.ru_utime-before.ru_utime,
                  child_system_s=after.ru_stime-before.ru_stime,
                  cumulative_children_maxrss_kib=after.ru_maxrss)
    write_json(folder / 'receipt.json', record)
    return record
