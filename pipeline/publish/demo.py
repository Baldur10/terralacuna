"""Build a compact symbolic atlas from synthetic inputs only."""
import math
import hashlib
import json
from pathlib import Path
from pipeline.observations.science import classify,audit
from pipeline.observations.beki import public_counts
from connections.synthetic import Registry,install,join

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

def make():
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
    return dict(width=W,height=H,classes=classes,passes=passes,edges=edges,
                version='1.0.0',synthetic=True,origin='Illustrative local grid · MIT',
                beki=public_counts())

if __name__=='__main__':
    data=json.dumps(make(),sort_keys=True,separators=(',',':'))
    Path('apps/web/data.js').write_text('const atlas='+data+'\n')
    print(hashlib.sha256(data.encode()).hexdigest())
