"""Reduce authoritative Rust outputs; no Python geometry/integration engine."""
import argparse,json,math
import numpy as np
from common import BASE,ROOT,sha,write_json
from ingest import source_workbook

CONVENTIONAL=['sterimol_l','sterimol_b1','sterimol_b5','percent_buried_volume','pyr_p']
REGIONAL=['quadrant_min_A3','quadrant_max_A3','adjacent_difference_max_A3','octant_min_A3','octant_max_A3','octant_fraction_sd_pp']
ELECTRONIC=['nbo_P_boltz','fmo_e_homo_boltz','fmo_e_lumo_boltz']


def values(c):
    assert all(c[k]['status']=='success' for k in ['sterimol','buried_volume','pyramidalization'])
    return {**{'sterimol_'+k:v for k,v in c['sterimol']['value'].items()},**c['buried_volume']['value']['summary'],**c['pyramidalization']['value']}


def region_summary(quads,octants,radius=3.5):
    """Extrema over all three donor frames; mean SD within eight-bin frames."""
    q=np.asarray(quads);o=np.asarray(octants);den=4*math.pi*radius**3/3/8
    return [float(q.min()),float(q.max()),float(abs(q-np.roll(q,1,axis=1)).max()),
            float(o.min()),float(o.max()),float(np.std(o/den*100,axis=1).mean())]


def reduce_row(r):
    assert 'error' not in r,r
    raw=r['result'];cs=raw['descriptors']['conformers'];precision=raw['precision'];mid=int(r['ligand_id'])
    assert len(cs)==len(precision)>0
    matrix=np.array([[values(c)[f] for f in CONVENTIONAL] for c in cs])
    native=raw['sensitivity']['statistics']['descriptors']
    # Cross-check Rust reductions against independent arithmetic, not a replacement engine.
    for j,f in enumerate(CONVENTIONAL):
        for key,expect in [('minimum',matrix[:,j].min()),('maximum',matrix[:,j].max()),('mean',matrix[:,j].mean()),('standard_deviation',matrix[:,j].std())]:
            assert math.isclose(native[f][key],expect,rel_tol=2e-12,abs_tol=2e-12),(r['id'],f,key)
    regions=[];grid_regions=[];certified_total=[];numerical=[];profiles=[];conformer_rows=[]
    for c,p,v in zip(cs,precision,matrix):
        assert 'error' not in p,p
        orientations=p['result']['certified_regions']
        assert len(orientations)==3
        region=[a['volumes'] for a in orientations]
        if not all(a['target_met'] for a in region):raise ValueError(('uncertified budget failure',r['id'],c['identifier']))
        cr=region_summary([[x['volume_angstrom3'] for x in a['quadrants']] for a in region],[[x['volume_angstrom3'] for x in a['octants']] for a in region])
        grid=c['buried_volume']['value']['orientations']
        gr=region_summary([a['quadrants'] for a in grid],[a['octants'] for a in grid])
        regions.append(cr);grid_regions.append(gr)
        total=float(np.mean([a['total']['percent_buried_volume']['estimate'] for a in region]));certified_total.append(total)
        bound=max(a['total']['percent_buried_volume']['absolute_error_bound'] for a in region)
        numerical.append(dict(identifier=c['identifier'],grid_minus_certified_total_pp=float(v[3]-total),
            certified_total_bound_pp=bound,max_region_bound_A3=max(x['absolute_error_bound_angstrom3'] for a in region for x in a['quadrants']+a['octants']),
            grid_minus_certified_region=(np.array(gr)-cr).tolist(),integrations=[dict(cells=a['cells_evaluated'],seconds=a['elapsed_seconds'],target_met=a['target_met']) for a in region]))
        if orientations[0]['radius_profile']:
            panels=[]
            for orient in orientations:
                entries=orient['radius_profile']['entries'];assert all(e['result']['target_met'] for e in entries)
                radii=np.array([e['radius_angstrom'] for e in entries]);vol=np.array([e['result']['total']['volume_angstrom3'] for e in entries])
                sphere=4*np.pi*radii**3/3
                panels.append(np.r_[vol/sphere*100,np.diff(vol)/np.diff(sphere)*100])
            profiles.append(np.mean(panels,axis=0).tolist())
        conformer_rows.append(dict(identifier=c['identifier'],conventional=v.tolist(),regional=cr,grid_regional=gr,
            certified_total_pp=total,energy=c['energy']))
    regions=np.asarray(regions);grid_regions=np.asarray(grid_regions)
    features=dict(B_single=matrix[0].tolist(),C_mean=matrix.mean(axis=0).tolist(),
        C_ensemble=np.concatenate([f(matrix,axis=0) for f in [np.min,np.max,np.mean,np.std,np.ptp]]).tolist(),
        D_single=np.r_[matrix[0],regions[0]].tolist(),D_mean=np.r_[matrix.mean(axis=0),regions.mean(axis=0)].tolist(),
        D_grid_single=np.r_[matrix[0],grid_regions[0]].tolist(),E_single=np.r_[matrix[0],profiles[0]].tolist())
    b=matrix[0].copy();b[3]=certified_total[0];features['B_certified']=b.tolist()
    for p in raw['population_analyses']:
        features['weighted_'+str(p['temperature_k'])]=[p['statistics']['descriptors'][f]['weighted_mean'] for f in CONVENTIONAL]
    return dict(id=r['id'],ligand_id=mid,lane=r['lane'],n_conformers=len(cs),features=features,
        numerical=numerical,conformers=conformer_rows,conformer_sd=matrix.std(axis=0).tolist(),
        regional_sd=regions.std(axis=0).tolist(),profiles_first=profiles[0])


def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=__import__('pathlib').Path,required=True);p.add_argument('--out',type=__import__('pathlib').Path,required=True);a=p.parse_args()
    a.out.mkdir(exist_ok=False);rows=[];errors=[];wb=source_workbook()
    for line in a.input.read_text().splitlines():
        r=json.loads(line)
        try:
            row=reduce_row(r)
            if row['ligand_id'] in wb:
                electronic=[wb[row['ligand_id']].get(k) for k in ELECTRONIC]
                row['features']['G_electronic']=electronic
                row['features']['G_combined']=row['features']['C_mean']+electronic
            rows.append(row)
        except Exception as e:errors.append(dict(id=r['id'],error=repr(e)))
    write_json(a.out/'features.json',rows,exclusive=True)
    write_json(a.out/'receipt.json',dict(source=str(a.input),sha256=sha(a.input),reducer_sha256=sha(__import__('pathlib').Path(__file__)),
        rows=len(rows),failures=errors,definitions=dict(conventional=CONVENTIONAL,regional=REGIONAL,electronic=ELECTRONIC,
        radius='first original state; mean across 3 frames of percent occupied ball at R=3,3.5,4,4.5 A followed by incremental shell occupied fractions',
        statistics='population SD; each enumerated conformer counts once; range=max-min')),exclusive=True)
    print('feature rows',len(rows),'failures',errors,flush=True)


if __name__=='__main__':main()
