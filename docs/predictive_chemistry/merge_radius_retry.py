"""Attach separately computed radius certificates; never rewrite the first run."""
import json
from common import BASE,sha,write_json


def main():
    source=BASE/'native_mapped_v1/stdout.txt';retry=BASE/'native_radius_retry_v1/stdout.txt'
    original={r['id']:r for r in map(json.loads,source.read_text().splitlines())}
    replacements=list(map(json.loads,retry.read_text().splitlines()));assert len(replacements)==3
    changes=[]
    for r in replacements:
        assert 'error' not in r
        old=original[r['id']]['result'];new=r['result']
        assert old['descriptors']['conformers'][0]==new['descriptors']['conformers'][0]
        oldp=old['precision'][0];newp=new['precision'][0];assert oldp['identifier']==newp['identifier']
        for a,b in zip(oldp['result']['certified_regions'],newp['result']['certified_regions']):
            assert a['plane_atom_index']==b['plane_atom_index']
            profile=b['radius_profile'];assert profile['all_targets_met']
            a['radius_profile']=profile
        changes.append(dict(id=r['id'],identifier=oldp['identifier'],field='first conformer radius_profile only',budget=2097152,tolerance_A3=.05))
    out=BASE/'native_complete_v2';out.mkdir(exist_ok=False)
    with (out/'stdout.txt').open('x') as f:
        for k in sorted(original):f.write(json.dumps(original[k],separators=(',',':'))+'\n')
    write_json(out/'merge_receipt.json',dict(source_sha256=sha(source),retry_sha256=sha(retry),changes=changes,
        interpretation='Derived assembly of unchanged native observations plus successful fixed-tolerance, higher-budget profiles; original failures remain frozen'),exclusive=True)


if __name__=='__main__':main()
