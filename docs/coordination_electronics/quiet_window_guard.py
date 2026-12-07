"""Temporarily pause explicitly authorized GUI processes and always restore them.

The saved plan supplies exact PID/start-time/executable identities. This never
signals a process group, terminal command runner, desktop shell or system service.
Run detached so interruption of the agent does not prevent the bounded restore.
"""
import argparse,json,os,signal,time
from pathlib import Path
from common import utc,sha

def identity(pid):
    p=Path('/proc')/str(pid)
    try:
        raw=(p/'stat').read_text();fields=raw[raw.rindex(')')+2:].split()
        return dict(pid=pid,name=raw[raw.index('(')+1:raw.rindex(')')],state=fields[0],start_ticks=fields[19],exe=str((p/'exe').resolve()),uid=p.stat().st_uid)
    except (OSError,ValueError,IndexError):return None

def matches(actual,expected):
    return actual is not None and all(actual[k]==expected[k] for k in ['pid','name','start_ticks','exe','uid'])

def main():
    p=argparse.ArgumentParser();p.add_argument('--plan',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--max-seconds',type=int,default=900);a=p.parse_args()
    assert 1<=a.max_seconds<=1800
    plan=json.loads(a.plan.read_text());assert plan['explicit_user_authorization']
    a.output.mkdir(exist_ok=True);journal=a.output/'guard.json';assert not journal.exists()
    record=dict(started_utc=utc(),guard_pid=os.getpid(),max_seconds=a.max_seconds,plan_sha256=sha(a.plan),controller_sha256=sha(Path(__file__)),status='starting',events=[])
    def save():journal.write_text(json.dumps(record,indent=2)+'\n')
    def interrupted(signum,frame):raise SystemExit(f'guard received signal {signum}')
    signal.signal(signal.SIGTERM,interrupted);signal.signal(signal.SIGINT,interrupted)
    touched=[];save()
    try:
        for expected in plan['targets']:
            actual=identity(expected['pid']);assert matches(actual,expected),(expected,actual)
            assert actual['uid']==os.getuid() and actual['name'] in ['warp-terminal','Discord']
            assert actual['state'] not in ['T','t','Z'],'Do not take ownership of an already stopped or dead process'
            # Record before the signal so the finally block covers interruption.
            touched.append(expected);os.kill(expected['pid'],signal.SIGSTOP)
            record['events'].append(dict(action='SIGSTOP',utc=utc(),target=expected));save()
        record['status']='paused';save();deadline=time.monotonic()+a.max_seconds
        while time.monotonic()<deadline and not (a.output/'release').exists():time.sleep(1)
        record['restore_reason']='release requested' if (a.output/'release').exists() else 'watchdog deadline'
    finally:
        signal.signal(signal.SIGTERM,signal.SIG_IGN);signal.signal(signal.SIGINT,signal.SIG_IGN)
        failures=[]
        for expected in reversed(touched):
            actual=identity(expected['pid'])
            if matches(actual,expected):
                try:
                    os.kill(expected['pid'],signal.SIGCONT)
                    record['events'].append(dict(action='SIGCONT',utc=utc(),target=expected))
                except ProcessLookupError:record['events'].append(dict(action='process exited before restore',utc=utc(),target=expected))
                except OSError as exc:failures.append(dict(target=expected,error=str(exc)))
            else:record['events'].append(dict(action='no signal: process exited or identity changed',utc=utc(),target=expected))
        record['status']='restore_failed' if failures else 'restored';record['restore_failures']=failures;record['finished_utc']=utc();save()

if __name__=='__main__':main()
