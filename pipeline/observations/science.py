"""Binary synthetic profile only. Coverage comes from a separate acquisition mask."""
from collections import Counter
import hashlib
import json
import numpy as np
import rasterio

N = 255

def classify(e, f, w, footprint=None):
    if any(v not in (0, 1, N) for v in (e, f, w, footprint) if v is not None):
        return None, 'invalid_code'
    if footprint == 0:
        return (None, 'footprint_conflict') if any(v != N for v in (e,f,w)) else ('not_acquired','outside')
    if e == N:
        return None, 'coverage_unknown'
    if e:
        return (None,'conflict') if f == 1 else ('unreadable_or_masked','excluded')
    if N in (f,w):
        return None,'missing_input'
    if f and not w:
        return None,'union_conflict'
    if w:
        return 'observed_water', 'mapped_flood' if f else 'water_only'
    return 'observed_dry','no_mapped_water'


def read_band(ds, grid=None):
    t = ds.transform
    key = (ds.crs, t, ds.res, ds.bounds, ds.shape, ds.tags().get('AREA_OR_POINT','Area'))
    if (not ds.crs or not ds.crs.is_projected or ds.crs.linear_units != 'metre'
            or (t.a,t.b,t.d,t.e) != (20,0,0,-20) or not np.isfinite(tuple(t)).all()
            or ds.count != 1 or ds.dtypes[0] != 'uint8' or ds.nodata != N
            or key[-1] != 'Area' or (grid is not None and key != grid)):
        raise ValueError('incompatible_grid_or_profile')
    raw = ds.read(1)
    mask = ds.read_masks(1)
    if not np.isin(mask,[0,255]).all():
        raise ValueError('invalid_mask')
    return key, raw, mask


def mosaic(items, footprint, reference=None):
    """Bounded co-windowed datasets. reference is (vintage, dataset), never inferred."""
    grid, fp, fm = read_band(footprint)
    if not items or len({i for time,i,bands in items}) != len(items):
        raise ValueError('missing_or_duplicate_item')
    sources = []
    for time, item, bands in sorted(items):
        if len(bands) != 3:
            raise ValueError('expected_EFW')
        sources.append((time,item,[read_band(ds,grid)[1:] for ds in bands]))
    if reference is not None:
        vintage, ds = reference
        if not vintage:
            raise ValueError('missing_vintage')
        _, ref, rm = read_band(ds,grid)
    for p in np.ndindex(fp.shape):
        candidates = []
        for time,item,bands in sources:
            raw = [int(a[p]) for a,m in bands]
            valid = [bool(m[p]) for a,m in bands]
            values = [x if ok else N for x,ok in zip(raw,valid)]
            candidates.append(dict(item=item,time=time,raw=raw,valid=valid,values=values))
        cols = list(zip(*(c['values'] for c in candidates)))
        cover = int(fp[p]) if fm[p] else N
        best = min(candidates,key=lambda c:c['values'].count(N))
        state, reason = classify(*best['values'], cover)
        if any(set(col)-{0,1,N} for col in cols):
            state,reason = None,'invalid_code'
        elif any(len(set(col)-{N}) > 1 for col in cols):
            state,reason = None,'overlap_conflict'
        elif len(candidates)>1 and N in best['values'] and any(set(c)-{N} for c in cols):
            state,reason = None,'partial_overlap'
        r = None
        if reference is not None and rm[p] and ref[p] in (0,1):
            r = dict(vintage=vintage,value=int(ref[p]))
        yield dict(cell=p,state=state,reason=reason,coverage=cover,reference=r,
                   winner=best['item'] if state else None,values=best['values'],candidates=candidates)


def audit(rows):
    states = Counter(r['state'] or 'unresolved' for r in rows)
    cross = Counter(','.join(map(str,r['values'])) for r in rows)
    zero = [r for r in rows if r['values'][1]==0 and r['reason'] not in
            ('overlap_conflict','invalid_code','footprint_conflict','partial_overlap')]
    return dict(native_m=20,states=dict(states),cross=dict(cross),zeros=len(zero),
                excluded_zero=sum(r['values'][0]==1 for r in zero),
                missing_e_zero=sum(r['values'][0]==N for r in zero),
                fraction=sum(r['values'][0]==1 for r in zero)/len(zero) if zero else None,
                sha256=hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest())


def display(rows):
    blocks = {}
    for r in rows:
        i,j = r['cell']
        blocks.setdefault((i//5,j//5),Counter())[r['state'] or 'unresolved'] += 1
    for cell,counts in blocks.items():
        modes = [k for k,v in counts.items() if v==max(counts.values())]
        yield dict(cell=cell,display_m=100,counts=dict(counts),n=sum(counts.values()),
                   valid=counts['observed_water']+counts['observed_dry'],
                   mode=modes[0] if len(modes)==1 else 'mixed')
