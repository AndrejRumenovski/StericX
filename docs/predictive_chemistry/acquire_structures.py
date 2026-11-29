"""Acquire original mapped ensembles, with individual immutable HTTP receipts."""
import json
from concurrent.futures import ThreadPoolExecutor
from common import BASE,fetch,write_json


def main():
    rows=json.loads((BASE/'ingestion_v1/observations.json').read_text())
    ids=sorted({r['ligand_id'] for r in rows if r['ligand_id'] is not None})
    api='https://descriptor-libraries.molssi.org/api/kraken'
    jobs=[(f'structures/{mid}/molecule.json',f'{api}/molecules/{mid}') for mid in ids]
    receipts=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        receipts.extend(pool.map(lambda x:fetch(*x),jobs))
    conformers=[]
    for mid,r in zip(ids,receipts):
        if r.get('status')!=200:continue
        data=json.loads((BASE/'sources/structures'/str(mid)/'molecule.json').read_text())
        for cid in sorted(data.get('conformers_id',[])):
            conformers.append((f'structures/{mid}/{cid}.sdf',f'{api}/conformers/export/{cid}.sdf'))
    print('metadata',len(ids),'original conformers',len(conformers),flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i,r in enumerate(pool.map(lambda x:fetch(*x),conformers)):
            receipts.append(r)
            if i%100==0:print('downloaded',i,'status',r.get('status'),flush=True)
    write_json(BASE/'structure_receipts.json',receipts,exclusive=True)
    print('complete',len(receipts),'failed',sum(r.get('status')!=200 for r in receipts),flush=True)


if __name__=='__main__':main()
