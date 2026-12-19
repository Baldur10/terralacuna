"""Build a compact symbolic atlas and publish the discovered adapter catalog."""
import math
import hashlib
import json
from pathlib import Path
from pipeline.observations.science import classify,audit
from connections.synthetic import install,join
from cases.beki.case import NOTICE
from packages.registry.registry import Registry
from packages.registry.sanitize import assert_public

W,H=36,44
raw={'0':[0,0,0,1],'F':[0,1,1,1],'W':[0,0,1,1],'X':[1,0,255,1],
     '?':[0,0,255,1],'O':[255,255,255,0],'!':[0,1,0,1]}
def grid(t):
    def sample(x,y):
        river=17+6*math.sin(y/6+t*.6)+2*math.cos(y/2.7)
        d=abs(x-river)
        edge=math.sin(x*.84+y*.31)+math.sin(y*1.7+x*.31)
        if x+y*.28<4+t*3: return 'O'
        if (x-28)**2+(y-32)**2<12+edge*2: return '?'
        if (x,y)==(16,17): return '!'
        if ((x-9)**2/47+(y-13)**2/80<1+edge*.13 or
            (x-28)**2/60+(y-8)**2/18<1+edge*.25 or x*.5+y>51+edge*2): return 'X'
        if d<1.4+edge*.23: return 'W'
        if d<4.5+edge*.74+t or abs(d-7+edge*.7)<.65: return 'F'
        return '0'
    return ''.join(sample(x,y) for y in range(H) for x in range(W))

def _unavailable_beki(reason):
    view={
        'kind':'unavailable',
        'synthetic':False,
        'contract':'1.0.0',
        'status':'unavailable',
        'reason':reason,
        'case':'beki',
        'notice':NOTICE,
        'scientificClearance':False,
        'passes':[],
        'blockers':[{'id':'adapter','status':'blocked','detail':'The GFM adapter is missing or quarantined.'}],
        'focus':None,
        'julyResidual':None,
        'tags':{
            'Data':'No archival counts are loaded.',
            'Interpretation':'A missing adapter is not a dry reading and is not a flood measurement.',
            'Situated knowledge':'None collected.',
            'Speculation':'None collected.',
        },
    }
    assert_public(view)
    return view

def _gfm_reason(found):
    if 'gfm' in found.active_adapters():
        return None
    for entry in found.quarantined.values():
        path=str(entry.get('path') or '').rstrip('/')
        if entry.get('id')=='gfm' or path.endswith('/gfm') or path=='gfm':
            return 'quarantined'
    return 'adapter_missing'

def _public_adapter_path(path, ident):
    """Keep catalog paths relative. An absolute discovery root must not leak."""
    name=ident if isinstance(ident,str) and ident else 'adapter'
    text=str(path or '').replace('\\','/').rstrip('/')
    if not text:
        return 'adapters/'+name
    candidate=Path(text)
    if candidate.is_absolute():
        try:
            relative=candidate.resolve().relative_to(Path.cwd().resolve()).as_posix()
        except ValueError:
            return 'adapters/'+name
        if relative.startswith('..'):
            return 'adapters/'+name
        return relative
    return text[2:] if text.startswith("./") else text

def _public_gap(gap, path, ident):
    record=dict(gap)
    record['where']=_public_adapter_path(record.get('where') or path, ident)
    return record

def _catalog(found):
    """Active public views plus active and quarantined catalog metadata."""
    active=found.active_adapters()
    adapters={}
    listed=[]
    for ident in sorted(active):
        entry=active[ident]
        view=entry['view']
        assert_public(view)
        adapters[ident]=view
        manifest=entry['manifest']
        listed.append({
            'id':ident,
            'version':manifest['version'],
            'contract':manifest['contract'],
            'kind':manifest['kind'],
            'access':manifest['access'],
            'capabilities':list(manifest['capabilities']),
            'needs':list(manifest['needs']),
            'path':_public_adapter_path(entry['path'], ident),
            'status':'active',
        })
    quarantined=[]
    for key in sorted(found.quarantined):
        entry=found.quarantined[key]
        ident=entry.get('id') or key
        path=_public_adapter_path(entry['path'], ident)
        quarantined.append({
            'id':ident,
            'key':key,
            'reason':entry['reason'],
            'path':path,
            'status':'unavailable',
            'gap':_public_gap(entry['gap'], entry['path'], ident),
        })
    if 'gfm' in active:
        beki=active['gfm']['view']
    else:
        beki=_unavailable_beki(_gfm_reason(found))
    return adapters,{'active':listed,'quarantined':quarantined},beki

def make(root='adapters/'):
    classes={}
    for k,args in raw.items():
        state,reason=classify(*args)
        classes[k]=dict(state=state,reason=reason,raw=args)
    passes=[]
    for t,date in enumerate(['2024-06-29','2024-07-04']):
        cells=grid(t)
        rows=[dict(cell=i,state=classes[c]['state'],values=raw[c][:3],reason=classes[c]['reason'])
              for i,c in enumerate(cells)]
        passes.append(dict(date=date,cells=cells,summary=audit(rows)))
    reg=Registry()
    install(reg,json.loads(Path('examples/corridor.json').read_text())['cells'])
    edges=[]
    for rule,target in [('check','mask'),('effort','birds'),('exposure','trade')]:
        edges.extend(join(reg,rule,'flood',target,'test'))
    found=Registry.discover(root)
    adapters,catalog,beki=_catalog(found)
    return dict(width=W,height=H,classes=classes,passes=passes,edges=edges,
                version='1.0.0',synthetic=True,origin='Illustrative local grid · MIT',
                beki=beki,adapters=adapters,catalog=catalog)

if __name__=='__main__':
    data=json.dumps(make(),sort_keys=True,separators=(',',':'))
    Path('apps/web/data.js').write_text('const atlas='+data+'\n')
    print(hashlib.sha256(data.encode()).hexdigest())
