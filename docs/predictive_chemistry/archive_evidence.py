"""Private frozen evidence bundle; never redistribute third-party source files.

Only the inventory/hashes are committed. Source PDFs and archives remain local,
following the repository policy in .gitignore. Restore refuses changed files.
"""
import argparse,gzip,hashlib,json,os,shutil,tarfile,tempfile
from pathlib import Path
from common import BASE,DOC,ROOT,sha,write_json


def selected():
    for p in sorted(BASE.rglob('*')):
        parts=p.relative_to(BASE).parts
        if p.is_symlink() or not p.is_file():continue
        if any(x in parts for x in ['target','__pycache__','engineering_source','installed','wheels']):continue
        if parts[:2]==('regression','build_v1'):continue
        # Ignore files reached through the two preparation-profile input symlinks.
        if p.resolve()!=p.absolute():continue
        yield p


def create(out):
    for name in ['reproduction_v1','preparation_profile_v1']:
        assert json.loads((BASE/name/'summary.json').read_text())['complete'],name
    for lane in ['references_inferred_v1','references_topology_v1']:
        assert json.loads((BASE/'regression'/lane/'result.json').read_text())['commands_completed'],lane
    out.mkdir(parents=True,exist_ok=False)
    paths=list(selected());files={str(p.relative_to(ROOT)):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in paths}
    archive=out/'evidence.tar.gz'
    with archive.open('xb') as raw,gzip.GzipFile(fileobj=raw,mode='wb',filename='',mtime=0,compresslevel=6) as gz,tarfile.open(fileobj=gz,mode='w|') as tar:
        for p in paths:
            info=tar.gettarinfo(str(p),arcname=str(p.relative_to(ROOT)))
            info.uid=info.gid=info.mtime=0;info.uname=info.gname='';info.mode=0o644
            with p.open('rb') as stream:tar.addfile(info,stream)
    manifest=dict(format=1,archive_path=str(archive.relative_to(ROOT)),archive_sha256=sha(archive),archive_bytes=archive.stat().st_size,
        files=files,excluded_regenerable=['compiler targets','isolated unchanged engineering source copy','installed binding/wheel binaries','regression adapter build directory'],
        excluded_symlinks='Preparation replay input symlinks point to source data separately included in the archive.',
        privacy='Local research bundle includes third-party source files under original notices. Only this manifest is committed; no source-data redistribution authorized by public accessibility.',
        scientific_scope='All research inputs, successful/failed native and quantum results, all model versions, fresh historical observations and independent-reference residuals.')
    write_json(out/'manifest.json',manifest,exclusive=True)
    write_json(DOC/'evidence_manifest.json',manifest,exclusive=True)
    print(json.dumps(dict(files=len(files),uncompressed_bytes=sum(x['bytes'] for x in files.values()),archive_bytes=manifest['archive_bytes'],archive_sha256=manifest['archive_sha256'])),flush=True)


def verify_or_restore(manifest_path,archive,destination,restore):
    m=json.loads(manifest_path.read_text());assert sha(archive)==m['archive_sha256'],'archive hash'
    seen=set();restored=0;existing=0
    with tarfile.open(archive,'r|gz') as tar:
        for member in tar:
            name=member.name;assert name in m['files'] and name not in seen,name
            path=Path(name);assert not path.is_absolute() and '..' not in path.parts,name
            assert member.isfile() and member.size==m['files'][name]['bytes'],name
            seen.add(name);target=destination/path
            assert target.resolve().is_relative_to(destination.resolve()),name
            stream=tar.extractfile(member);assert stream is not None
            digest=hashlib.sha256();temp=None;output=None
            if restore and not target.exists():
                target.parent.mkdir(parents=True,exist_ok=True)
                fd,temp=tempfile.mkstemp(prefix='.restore-',dir=target.parent);output=os.fdopen(fd,'wb')
            try:
                while chunk:=stream.read(1024*1024):
                    digest.update(chunk)
                    if output:output.write(chunk)
                assert digest.hexdigest()==m['files'][name]['sha256'],name
                if output:output.close();output=None
                if target.exists():
                    assert sha(target)==m['files'][name]['sha256'],('existing file differs; no overwrite',name)
                    existing+=1
                elif restore:
                    # Hard link is atomic and refuses a concurrently created target.
                    os.link(temp,target);restored+=1
                elif destination==ROOT:
                    raise FileNotFoundError(target)
            finally:
                if output:output.close()
                if temp:Path(temp).unlink()
    assert seen==set(m['files']),'missing archive members'
    print(json.dumps(dict(verified_members=len(seen),existing_exact=existing,restored=restored,archive_sha256=m['archive_sha256'])),flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['create','verify','restore']);p.add_argument('--output',type=Path)
    p.add_argument('--manifest',type=Path,default=DOC/'evidence_manifest.json');p.add_argument('--archive',type=Path)
    p.add_argument('--destination',type=Path,default=ROOT);a=p.parse_args()
    if a.action=='create':
        assert a.output is not None;create(a.output.resolve())
    else:
        m=json.loads(a.manifest.read_text());archive=a.archive or ROOT/m['archive_path']
        verify_or_restore(a.manifest,archive,a.destination.resolve(),a.action=='restore')


if __name__=='__main__':main()
