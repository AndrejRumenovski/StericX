"""Create checksummed portable science and local diagnostic evidence archives."""
import argparse,gzip,io,json,os,tarfile,subprocess
from pathlib import Path
from common import ROOT,BASE,DOC,sha,write_json,utc

def pack(path,files):
    rows=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)) for p in files]
    with path.open('xb') as output,gzip.GzipFile(fileobj=output,mode='wb',mtime=0,filename='') as zipped,tarfile.open(fileobj=zipped,mode='w|') as archive:
        data=(json.dumps(rows,indent=2,sort_keys=True)+'\n').encode();info=tarfile.TarInfo('CONTENTS_SHA256.json');info.size=len(data);info.mtime=0;archive.addfile(info,io.BytesIO(data))
        for p,r in zip(files,rows):
            assert sha(p)==r['sha256'],'Evidence changed while archiving: '+str(p)
            info=archive.gettarinfo(str(p),arcname=r['path']);info.uid=info.gid=0;info.uname=info.gname='';info.mtime=0
            with p.open('rb') as stream:archive.addfile(info,stream)
    with tarfile.open(path) as archive:
        for r in rows:
            import hashlib
            assert hashlib.file_digest(archive.extractfile(r['path']),'sha256').hexdigest()==r['sha256']
    return dict(path=str(path.relative_to(ROOT)),sha256=sha(path),bytes=path.stat().st_size,files=len(rows),uncompressed_bytes=sum(r['bytes'] for r in rows),verified=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();out=a.output.resolve();out.mkdir(exist_ok=False)
    # Compilation products are reproducible from Cargo.lock and source seals.
    # Full historical observation JSONLs stay in their protected local lanes;
    # final manifests and exact-comparison receipts are included here.
    skip_roots={'msrv_target','cross_target','tools'}
    skip_parts={'target','baseline_target','__pycache__','observations_v1','observations_final','build_v1','build_v2','build_final'}
    all_files=[]
    for folder,dirs,names in os.walk(BASE):
        here=Path(folder);rel=here.relative_to(BASE)
        dirs[:]=[d for d in dirs if d not in skip_parts and not (here==BASE and d in skip_roots) and here/d!=out]
        for name in names:
            f=here/name
            if f.is_symlink() or f.suffix=='.pyc':continue
            all_files.append(f)
    # Keep the exact validated observer adapter even though its build products
    # and large copied source/target trees are excluded.
    observer=sorted(p for p in (BASE/'regression/build_final/observer').rglob('*') if p.is_file())
    build_receipts=[p for p in (BASE/'regression/build_final').glob('*.json*') if p.is_file()]
    all_files=sorted(set(all_files+observer+build_receipts));science=[]
    for f in all_files:
        top=f.relative_to(BASE).parts[0]
        if top in {'regression','performance_build','parser_control_build','parser_control_build_v2','profiling_baseline','profiling_candidate','local_python_wheel'}:continue
        # Keep every measured trial/resource record and source seal, without
        # duplicating the legacy workload's large repeated descriptor tables.
        if top.startswith('benchmark_') and f.suffix!='.json':continue
        if f.name in {'xtbrestart','charges.bin'}:continue
        science.append(f)
    # Exact source molecular files and CIFs are compact, independently useful inputs.
    science+=sorted((DOC/'results/structures').glob('*.xyz'))
    science+=observer+build_receipts
    compact=pack(DOC/'results/scientific_evidence.tar.gz',sorted(set(science)))
    complete=pack(out/'diagnostic_evidence.tar.gz',all_files)
    result=dict(utc=utc(),source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),compact=compact,local_diagnostics=complete,
        excluded='Compiler/tool installations and large historical observation JSONLs; they remain preserved locally and are reproducible from original frozen inputs, Cargo.lock and replay commands. New raw predictions, geometries, quantum outputs, failed experiments and model configurations are included.',controller_sha256=sha(Path(__file__)))
    write_json(DOC/'results/archive_manifest.json',result);print(json.dumps(result,indent=2))

if __name__=='__main__':main()
