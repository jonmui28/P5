"""Bounded descriptive selection audit; no resistance target/model is defined."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
import csv
import json
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile
import numpy as np
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
SOURCES = {
    'normalized_composition': ('https://zenodo.org/records/15754300/files/EDX%20Data.zip?download=1', 1_500_000,
                              '19bf1110affe56014fd30adfca1b731694a029d88d14cc8c5aa9875d6137db3e'),
    'resistance': ('https://db.mdi.ruhr-uni-bochum.de/file/download/115585', 1_000_000,
                   'a51f4c32bb0c5a7fc00240be157f61ce543ccbab41a34b6656f8cbe7061a6ab7'),
}


def fetch(item):
    name, (url, cap, expected) = item
    with urlopen(url, timeout=30) as response:
        raw = response.read(cap+1)
    digest = sha256(raw).hexdigest()
    if len(raw)>cap or digest!=expected:
        raise ValueError('Small source changed or exceeded bound')
    return name, raw, {'url':url, 'bytes':len(raw), 'sha256':digest}


def table(blob, delimiter):
    return list(csv.DictReader(blob.decode('utf-8-sig').splitlines(), delimiter=delimiter))


def main():
    with ThreadPoolExecutor(max_workers=2) as pool:
        fetched = list(pool.map(fetch, SOURCES.items()))
    bodies = {name:raw for name,raw,_ in fetched}
    with ZipFile(BytesIO(bodies['normalized_composition'])) as archive:
        comp = table(archive.read('EDX Data/EDX_Results_normalized to metals.csv'), ';')
    raw_r = table(bodies['resistance'], ',')
    point = lambda row:tuple(float(row[key]) for key in ('x','y'))
    resistances = defaultdict(list)
    for row in raw_r:
        resistances[point(row)].append(float(row['R']))
    if len(comp)!=342 or len(resistances)!=342 or {point(row) for row in comp}!=set(resistances):
        raise ValueError('Expected exact342-site coordinate join')
    if any(len(values)!=30 or not np.isfinite(values).all() for values in resistances.values()):
        raise ValueError('Expected30 finite readings per site')
    # Coordinates are micrometres in both published small tables.
    positions = np.asarray([point(row) for row in comp], dtype=float)/1000
    fractions = np.asarray([[float(row[key]) for key in ('Co','Ni','La')] for row in comp])
    if not np.isfinite(fractions).all():
        raise ValueError('Nonfinite published normalized composition')
    totals=fractions.sum(axis=1,keepdims=True)
    valid_comp=np.all(fractions>=0,axis=1)&(totals[:,0]>0)
    strictly_positive_comp=np.all(fractions>0,axis=1)&(totals[:,0]>0)
    fractions=np.divide(fractions,totals,out=np.zeros_like(fractions),where=totals>0)
    retained = np.asarray([all(value>0 for value in resistances[point(row)]) for row in comp])
    sign_group = np.asarray(['all_positive' if all(v>0 for v in resistances[point(row)]) else
                            'all_negative' if all(v<0 for v in resistances[point(row)]) else 'mixed' for row in comp])
    result = {'sample':'0010669', 'filter':'Retain a site only if all30 recorded R values are strictlypositive',
              'site_count':342, 'retained':int(retained.sum()), 'removed':int((~retained).sum()),
              'removed_fraction':float((~retained).mean()), 'removed_sign_groups':{name:int(np.sum(sign_group==name)) for name in ('mixed','all_negative')},
              'sources':{name:receipt for name,_,receipt in fetched}, 'composition_order':['Co','Ni','La'],
              'composition_summaries':{}, 'position_summaries_mm':{}, 'composition_tercile_retention':{}, 'spatial_quartile_retention':{},
              'composition_validity':{'finite_nonnegative_positive_sum':int(valid_comp.sum()),'all_three_metals_strictly_positive':int(strictly_positive_comp.sum()),
                  'negative_entry_counts_by_element':{name:int(np.sum(fractions[:,j]<0)) for j,name in enumerate(('Co','Ni','La'))},
                  'R_allpositive_with_valid_composition':int(np.sum(retained&valid_comp)),
                  'joint_R_and_all_metals_strictpositive_retained':int(np.sum(retained&strictly_positive_comp))},
              'composition_coverage_population':'Only finite nonnegative positive-total metal-composition rows; resistance-only counts/positions retain all342sites',
              'no_model_fit':True, 'no_resistance_target_or_site_aggregation_defined':True}
    for name, mask in [('all', np.ones(342,dtype=bool)), ('retained',retained), ('removed',~retained)]:
        comp_mask=mask&valid_comp;values = fractions[comp_mask]; points = positions[mask]
        result['composition_summaries'][name] = {'count':int(comp_mask.sum()), 'mean_metal_fraction':values.mean(axis=0).tolist(),
             'min_metal_fraction':values.min(axis=0).tolist(), 'max_metal_fraction':values.max(axis=0).tolist(),
             'fraction_quantiles_0_25_50_75_100':np.quantile(values,[0,.25,.5,.75,1],axis=0,method='linear').tolist()}
        result['position_summaries_mm'][name] = {'centroid':points.mean(axis=0).tolist(),'min':points.min(axis=0).tolist(),'max':points.max(axis=0).tolist()}
    for index,name in enumerate(('Co','Ni','La')):
        cut = np.quantile(fractions[valid_comp,index],[1/3,2/3],method='linear')
        group = np.searchsorted(cut,fractions[:,index],side='right')
        result['composition_tercile_retention'][name] = {'cutpoints':cut.tolist(),'groups':[
            {'tercile':i+1,'sites':int(np.sum((group==i)&valid_comp)),'retained':int(np.sum((group==i)&retained&valid_comp)),
             'removed':int(np.sum((group==i)&~retained&valid_comp)),'retained_fraction':float(retained[(group==i)&valid_comp].mean())} for i in range(3)]}
    for index,name in enumerate(('x','y')):
        cut = np.quantile(positions[:,index],[.25,.5,.75],method='linear')
        group = np.searchsorted(cut,positions[:,index],side='right')
        result['spatial_quartile_retention'][name] = {'cutpoints_mm':cut.tolist(),'groups':[
            {'quartile':i+1,'sites':int(np.sum(group==i)),'retained':int(np.sum((group==i)&retained)),
             'removed':int(np.sum((group==i)&~retained)),'retained_fraction':float(retained[group==i].mean())} for i in range(4)]}
    composition_area = lambda mask:float(ConvexHull(fractions[mask,:2]).volume)
    spatial_area = lambda mask:float(ConvexHull(positions[mask]).volume)
    full = np.ones(342,dtype=bool)
    result['retained_convex_hull_area_fraction'] = {'composition_Co_Ni_plane_valid_rows_only':composition_area(retained&valid_comp)/composition_area(valid_comp),
                                                   'wafer_xy_plane':spatial_area(retained)/spatial_area(full)}
    result['limitations'] = ['All-positive is a hypothetical eligibility rule, not a validated instrument-quality criterion.',
        'Sign changes can reflect voltage offset/contact/current-level behavior; this audit does not establish their cause.',
        'Composition and wafer position covary in this gradient library, so their associations are not independent explanations.',
        'Published normalized metal entries include negatives; none are clipped, and composition-coverage summaries explicitly condition on valid composition rows.',
        'Convex-hull coverage measures outer envelope only and does not detect every interior hole.',
        'No performance comparison, target transformation or recommendation to discard these sites is made.']
    path = HERE/'RUHR_10669_POSITIVITY_SELECTION.json'
    if path.exists():
        raise FileExistsError('Preserve existing selection receipt')
    path.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
